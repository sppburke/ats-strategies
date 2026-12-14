# Ranking of the strategies for each future

*Back-tests in NinjaTrader on one contract, after modeled fees and slippage, 1 May 2019 to 8 December 2026. Fills use NinjaTrader's High resolution unless marked "standard fills". The settings were chosen on the same years, so expect less in real trading.*

The open-source strategy versions of the three repositories (ATS, NinjaBot, OrderFlox) on the 18 futures, best first. The basket to trade and the capital for each strategy: [PER-FUTURE-RESULTS.md](PER-FUTURE-RESULTS.md). The same data as a table file: [PER-FUTURE-ALL-RESULTS.csv](PER-FUTURE-ALL-RESULTS.csv). The settings of every ranked run: [PER-FUTURE-ALL-SETTINGS.json](PER-FUTURE-ALL-SETTINGS.json).

**How the ranking works**

- **Score** = average of two Sharpe ratios: all years, and since 2024. Higher is better.
- **Passed** strategies come first; inside each group the higher score comes first. A strategy passed if it traded at least 20 times a year on average, made money over the whole period, and had a positive Sharpe ratio in the test over time.
- **Test over time** = 2021 to 2024, each year with the setting that had been best in the years before. A year without a usable setting stayed in cash. *One setting* means that there was only one to choose from, and not always the one in the file: the test then shows how those years went, not that the setting could have been found in advance.
- **January choice** (index futures only) = 2021 to 2026, each January the setting was chosen from a full list, using only the years before. Where it exists, it is the better test. An empty field means that there is no usable result, or only one original setting.
- **Don't trade** a strategy that failed, even if its score is high, or one whose size limit is 0.
- **Size limit, one order** = how many contracts fit into 0.75% of the usual volume in the thinnest minute in which the strategy traded (last 252 trading days), with one order a minute. 0 means that not even one contract fits. The basket uses [stricter limits](PER-FUTURE-RESULTS.md#managing-the-size).
- **Plain and Optimized** are different programs. The plain versions (VORB, VBreak2, Momentum) keep the original rules; the Optimized ones have extra rules and filters. Plain VORB, TS4, Momentum, Impulse and Range were tested only with their original settings, scaled to each market.
- **Links** open a file with the tested settings. Every strategy that passed has one, and so does each future's number 1. For the others, find the run ID in the CSV file and look up its settings in the JSON file. The headers of ATS Strategies 182, 184, 185, 223, 287 and 292 also name an earlier screening; this ranking has the later results.
- **ATS Strategies 182, 184, 185 and 287** trade on the past results of other strategies. That input covers only 15 May 2023 to 13 November 2026, so they have no trades outside these dates, and their test over time rests on 2024 alone.
- **CL:** 218 trading days between 6 March 2020 and 8 January 2021 are left out, because the joined price series of the contracts is at or below zero there and NinjaTrader can then refuse stops and targets.
- **Standard fills.** ATS Strategy 120b Optimized and ATS Strategy 120c Optimized use a second bar series, which NinjaTrader cannot test with High fill resolution. They ran with Standard fills, so trust their figures less. They are marked in the tables.

## The best three for each future

| Future | 1 | 2 | 3 |
|---|---|---|---|
| [**MNQ**](#mnq) Micro E-mini Nasdaq-100 | [OrderFlox VORB Optimized][OpenVORBOptimized-MNQ]<br>passed, one setting, score 2.40 | [OrderFlox VORB][OpenVORB-MNQ]<br>passed, one setting, score 2.38 | [OrderFlox VBreak2][OpenVBreak2-MNQ] **(basket)**<br>passed, score 2.16 |
| [**ZN**](#zn) 10-Year T-Note | [ATS Strategy 4 Enhanced Optimized][Strategy4EnhancedOptimized-ZN]<br>loses money, score -0.48 | ATS Strategy 159 Optimized<br>loses money, score -0.60 | ATS Strategy 4455 Optimized<br>loses money, score -0.70 |
| [**ZF**](#zf) 5-Year T-Note | [ATS Strategy 134 Optimized][Strategy134Optimized-ZF]<br>failed the test over time, score 0.28 | ATS Strategy 4 Enhanced Optimized<br>loses money, score -0.37 | ATS Strategy 223 (published rules)<br>loses money, score -0.63 |
| [**ZT**](#zt) 2-Year T-Note | [ATS Strategy 101v2 Optimized][Strategy101v2Optimized-ZT]<br>failed the test over time, score -0.05 | ATS Strategy 4 Enhanced Optimized<br>loses money, score -0.05 | ATS Strategy 4455 Optimized<br>loses money, score -0.09 |
| [**ES**](#es) E-mini S&P 500 | [OrderFlox PressureFlow Optimized][OpenPressureFlowOptimized-ES]<br>passed, one setting, score 1.46 | [OrderFlox VORB Optimized][OpenVORBOptimized-ES]<br>passed, one setting, score 1.41 | [ATS Strategy 2 Enhanced Optimized][Strategy2EnhancedOptimized-ES]<br>passed, one setting, score 1.40 |
| [**MES**](#mes) Micro E-mini S&P 500 | [OrderFlox PressureFlow Optimized][OpenPressureFlowOptimized-MES] **(basket)**<br>passed, one setting, score 1.33 | [OrderFlox VBreak2 Optimized][OpenVBreak2Optimized-MES]<br>passed, one setting, score 1.18 | [OrderFlox VBreak1 Optimized][OpenVBreak1Optimized-MES]<br>passed, one setting, score 1.13 |
| [**TN**](#tn) Ultra 10-Year T-Note | [OrderFlox PressureFlow][OpenPressureFlow-TN]<br>failed the test over time, score 0.11 | ATS Strategy 4 Enhanced Optimized<br>failed the test over time, score 0.06 | ATS Strategy 134 Optimized<br>loses money, score -0.11 |
| [**FGBL**](#fgbl) Euro-Bund | [NinjaBot Impulse Optimized][OpenImpulseOptimized-FGBL]<br>failed the test over time, score 0.45 | ATS Strategy 101v2 Optimized<br>failed the test over time, score 0.40 | ATS Strategy 134 Optimized<br>failed the test over time, score 0.05 |
| [**CL**](#cl) Crude Oil (WTI) | [OrderFlox PressureFlow][OpenPressureFlow-CL]<br>passed, size limit 0, score 0.78 | [ATS Strategy 182 (published rules)][Strategy182PortfolioAcceleration-CL]<br>passed, size limit 0, score 0.44 | [ATS Strategy 134 Optimized][Strategy134Optimized-CL]<br>passed, size limit 0, score 0.39 |
| [**FGBM**](#fgbm) Euro-Bobl | [ATS Strategy 101v2 Optimized][Strategy101v2Optimized-FGBM]<br>loses money, score -0.43 | ATS Strategy 134 Optimized<br>loses money, score -0.78 | ATS Strategy 159 Optimized<br>loses money, score -0.85 |
| [**NQ**](#nq) E-mini Nasdaq-100 | [OrderFlox VORB][OpenVORB-NQ] **(basket)**<br>passed, one setting, score 2.39 | [OrderFlox VORB Optimized][OpenVORBOptimized-NQ]<br>passed, one setting, score 2.35 | [OrderFlox PressureFlow][OpenPressureFlow-NQ]<br>passed, size limit 0, score 2.19 |
| [**UB**](#ub) Ultra T-Bond | [ATS Strategy 223 (published rules)][Strategy223WednesdayShort-UB]<br>loses money, score -0.31 | OrderFlox PressureFlow<br>loses money, score -0.35 | ATS Strategy 101v2 Optimized<br>loses money, score -0.41 |
| [**FGBS**](#fgbs) Euro-Schatz | [ATS Strategy 101v2 Optimized][Strategy101v2Optimized-FGBS]<br>loses money, score -0.10 | ATS Strategy 1 Enhanced Optimized<br>loses money, score -0.85 | ATS Strategy 185 (published rules)<br>loses money, score -0.87 |
| [**ZB**](#zb) 30-Year T-Bond | [ATS Strategy 4 Enhanced Optimized][Strategy4EnhancedOptimized-ZB]<br>loses money, score -0.11 | OrderFlox PressureFlow<br>loses money, score -0.39 | ATS Strategy 134 Optimized<br>loses money, score -0.67 |
| [**FESX**](#fesx) Euro Stoxx 50 | [OrderFlox PressureFlow][OpenPressureFlow-FESX]<br>loses money, score 0.69 | ATS Strategy 185 (published rules)<br>failed the test over time, score 0.43 | ATS Strategy 134 Optimized<br>failed the test over time, score 0.42 |
| [**ZQ**](#zq) 30-Day Fed Funds | [ATS Strategy 112 Optimized][Strategy112Optimized-ZQ]<br>loses money, score -0.89 | NinjaBot Range Optimized<br>loses money, score -2.35 | ATS Strategy 101v2 Optimized<br>loses money, score -2.92 |
| [**NG**](#ng) Natural Gas | [OrderFlox PressureFlow][OpenPressureFlow-NG]<br>passed, size limit 0, score 0.84 | [ATS Strategy 115 Optimized][Strategy115Optimized-NG]<br>passed, size limit 0, score 0.43 | [ATS Strategy 134 Optimized][Strategy134Optimized-NG]<br>passed, size limit 0, score 0.28 |
| [**ZC**](#zc) Corn | [ATS Strategy 101v2 Optimized][Strategy101v2Optimized-ZC]<br>loses money, score -0.45 | NinjaBot Impulse Optimized<br>loses money, score -0.69 | ATS Strategy 4455 Optimized<br>loses money, score -0.77 |

**(basket)** marks the strategies of the recommended basket: 4 ES VBreak1 Optimized, 6 MES PressureFlow Optimized, 11 MNQ VBreak2 and 3 NQ VORB. It is chosen as a mix, so it does not always use a future's number 1.

## MNQ

Micro E-mini Nasdaq-100. Capital for one contract: $13,923 (three times the initial margin of 8 December). 55 strategies ranked, 34 passed.

| # | Strategy | Result | Score | Sharpe, all years | Sharpe since 2024 | Test over time, 2021 to 2024 | January choice, 2021 to 2026 | Net a year | Net, all years | Largest drawdown | Calmar | Profit factor | Winners | Average trade | Trades | Trades a year | Longest losing streak | Minutes held, average | Size limit, one order | Bars |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | [OrderFlox VORB Optimized][OpenVORBOptimized-MNQ] *(one setting)* | **passed** | **2.40** | 2.19 | 2.60 | 2.60 | 2.02 | $5,964 | $46,507 | $1,857 | 3.21 | 1.47 | 38% | $26.95 | 1,726 | 221 | 14 | 146 | 12 | 1 min |
| 2 | [OrderFlox VORB][OpenVORB-MNQ] *(one setting)* | **passed** | **2.38** | 2.31 | 2.46 | 2.90 |  | $7,023 | $54,762 | $2,078 | 3.38 | 1.45 | 46% | $31.73 | 1,726 | 221 | 7 | 189 | 12 | 1 min |
| 3 | [OrderFlox VBreak2][OpenVBreak2-MNQ] **(basket)** | **passed** | **2.16** | 2.07 | 2.26 | 1.39 | 1.36 | $4,890 | $38,128 | $2,044 | 2.39 | 1.26 | 66% | $10.13 | 3,765 | 483 | 11 | 67 | 12 | 1 min |
| 4 | [NinjaBot Momentum Optimized][OpenMomentumOptimized-MNQ] *(one setting)* | **passed** | **2.04** | 1.11 | 2.97 | 0.06 | 1.22 | $1,111 | $8,663 | $3,780 | 0.29 | 1.37 | 53% | $14.04 | 617 | 79 | 7 | 25 | 10 | 15 min |
| 5 | [OrderFlox PressureFlow][OpenPressureFlow-MNQ] | **passed** | **2.01** | 1.76 | 2.27 | 1.68 | 1.61 | $4,645 | $36,219 | $2,476 | 1.88 | 1.64 | 58% | $45.56 | 795 | 102 | 9 | 260 | 1 | 1 min |
| 6 | [OrderFlox PressureFlow Optimized][OpenPressureFlowOptimized-MNQ] *(one setting)* | **passed** | **1.91** | 1.60 | 2.22 | 1.81 | 1.26 | $2,556 | $19,928 | $1,837 | 1.39 | 1.75 | 51% | $38.03 | 524 | 67 | 8 | 143 | 12 | 1 min |
| 7 | [OrderFlox VBreak2 Optimized][OpenVBreak2Optimized-MNQ] *(one setting)* | **passed** | **1.88** | 2.00 | 1.76 | 2.46 | 1.83 | $3,438 | $26,806 | $1,008 | 3.41 | 1.34 | 64% | $9.94 | 2,696 | 346 | 10 | 57 | 12 | 1 min |
| 8 | [NinjaBot Momentum][OpenMomentum-MNQ] *(one setting)* | **passed** | **1.77** | 0.75 | 2.79 | 0.42 |  | $992 | $7,732 | $5,022 | 0.20 | 1.15 | 52% | $7.29 | 1,060 | 136 | 10 | 46 | 8 | 15 min |
| 9 | [OrderFlox VBreak1 Optimized][OpenVBreak1Optimized-MNQ] *(one setting)* | **passed** | **1.56** | 1.60 | 1.53 | 1.90 | 1.33 | $3,463 | $27,004 | $2,104 | 1.65 | 1.50 | 42% | $27.17 | 994 | 127 | 12 | 145 | 13 | 1 min |
| 10 | [OrderFlox VBreak1][OpenVBreak1-MNQ] | **passed** | **1.40** | 1.45 | 1.35 | 1.32 | 1.40 | $3,304 | $25,764 | $2,328 | 1.42 | 1.47 | 44% | $26.95 | 956 | 123 | 10 | 153 | 13 | 1 min |
| 11 | [OrderFlox MORB V1 Overnight Optimized][OpenMORBV1OvernightOptimized-MNQ] *(one setting)* | **passed** | **1.37** | 1.12 | 1.62 | 1.08 | 1.06 | $2,926 | $22,819 | $2,101 | 1.39 | 1.26 | 36% | $15.88 | 1,437 | 184 | 16 | 166 | 7 | 2 min |
| 12 | [NinjaBot TS4][OpenTS4-MNQ] *(one setting)* | **passed** | **1.28** | 0.51 | 2.05 | 0.15 |  | $430 | $3,353 | $1,769 | 0.24 | 1.08 | 82% | $1.25 | 2,677 | 343 | 5 | 22 | 3 | 1 min |
| 13 | [NinjaBot Trend][OpenTrend-MNQ] | **passed** | **1.22** | 0.54 | 1.91 | 0.34 | 0.32 | $769 | $5,996 | $4,574 | 0.17 | 1.10 | 49% | $4.24 | 1,415 | 181 | 9 | 56 | 12 | 15 min |
| 14 | [ATS Strategy 115 Optimized][Strategy115Optimized-MNQ] *(one setting)* | **passed** | **1.20** | 0.90 | 1.50 | 0.73 |  | $3,418 | $26,650 | $4,175 | 0.82 | 1.15 | 49% | $9.87 | 2,700 | 346 | 11 | 130 | 15 | 60 min |
| 15 | [NinjaBot Impulse Optimized][OpenImpulseOptimized-MNQ] *(one setting)* | **passed** | **1.18** | 0.99 | 1.37 | 0.97 |  | $3,838 | $29,927 | $4,513 | 0.85 | 1.24 | 40% | $25.19 | 1,188 | 152 | 12 | 364 | 2 | 5 min |
| 16 | [ATS Strategy 1 Enhanced Optimized][Strategy1EnhancedOptimized-MNQ] *(one setting)* | **passed** | **1.12** | 0.68 | 1.57 | 0.72 |  | $1,485 | $11,580 | $2,485 | 0.60 | 1.18 | 35% | $10.40 | 1,113 | 143 | 14 | 212 | 1 | 28 min |
| 17 | [NinjaBot Range Optimized][OpenRangeOptimized-MNQ] *(one setting)* | **passed** | **0.95** | 0.61 | 1.30 | 0.45 |  | $2,315 | $18,053 | $5,856 | 0.40 | 1.06 | 57% | $2.81 | 6,422 | 824 | 9 | 112 | 2 | 5 min |
| 18 | [NinjaBot Volatility Optimized][OpenVolatilityOptimized-MNQ] *(one setting)* | **passed** | **0.92** | 0.61 | 1.24 | 0.84 |  | $1,963 | $15,309 | $5,625 | 0.35 | 1.10 | 44% | $6.08 | 2,518 | 323 | 14 | 88 | 11 | 5 min |
| 19 | [NinjaBot Trend Optimized][OpenTrendOptimized-MNQ] *(one setting)* | **passed** | **0.92** | 0.60 | 1.23 | 0.68 |  | $1,309 | $10,206 | $3,515 | 0.37 | 1.13 | 49% | $7.50 | 1,360 | 174 | 8 | 58 | 10 | 15 min |
| 20 | [ATS Strategy 4 Enhanced Optimized][Strategy4EnhancedOptimized-MNQ] *(one setting)* | **passed** | **0.90** | 0.75 | 1.05 | 0.63 |  | $1,879 | $14,649 | $2,892 | 0.65 | 1.34 | 47% | $38.25 | 383 | 49 | 7 | 586 | 3 | 55 min |
| 21 | [NinjaBot TS4 Optimized Hold-Limited][OpenTS4OptimizedHoldLimited-MNQ] *(one setting)* | **passed** | **0.88** | 0.59 | 1.17 | 0.41 |  | $705 | $5,496 | $3,132 | 0.23 | 1.17 | 91% | $3.02 | 1,818 | 233 | 3 | 32 | 3 | 1 min |
| 22 | [ATS Strategy 210A Optimized][Strategy210AOptimized-MNQ] *(one setting)* | **passed** | **0.86** | 0.78 | 0.95 | 0.79 |  | $2,559 | $19,953 | $4,686 | 0.55 | 1.18 | 47% | $11.18 | 1,784 | 229 | 12 | 182 | 2 | 60 min |
| 23 | [OrderFlox MORB V2 Overnight Optimized][OpenMORBV2OvernightOptimized-MNQ] *(one setting)* | **passed** | **0.82** | 0.59 | 1.05 | 0.55 |  | $1,631 | $12,718 | $3,800 | 0.43 | 1.14 | 50% | $10.60 | 1,200 | 154 | 9 | 231 | 8 | 1 min |
| 24 | [NinjaBot TS4 Optimized][OpenTS4Optimized-MNQ] *(one setting)* | **passed** | **0.76** | 0.61 | 0.91 | 0.71 |  | $1,039 | $8,099 | $3,970 | 0.26 | 1.11 | 78% | $4.51 | 1,796 | 230 | 5 | 59 | 2 | 1 min |
| 25 | [ATS Strategy 210B Optimized][Strategy210BOptimized-MNQ] *(one setting)* | **passed** | **0.74** | 0.65 | 0.83 | 0.97 |  | $2,776 | $21,644 | $6,073 | 0.46 | 1.12 | 45% | $8.93 | 2,423 | 311 | 10 | 224 | 1 | 60 min |
| 26 | [ATS Strategy 159 Optimized][Strategy159Optimized-MNQ] *(one setting)* | **passed** | **0.72** | 0.56 | 0.89 | 1.51 |  | $1,105 | $8,615 | $3,931 | 0.28 | 1.16 | 52% | $5.52 | 1,562 | 200 | 12 | 64 | 14 | 8 min |
| 27 | [ATS Strategy 134 Optimized][Strategy134Optimized-MNQ] *(one setting)* | **passed** | **0.71** | 0.47 | 0.94 | 0.47 |  | $842 | $6,568 | $2,154 | 0.39 | 1.15 | 43% | $8.11 | 810 | 104 | 12 | 62 | 23 | 21 min |
| 28 | [ATS Strategy 131 Optimized][Strategy131Optimized-MNQ] *(one setting)* | **passed** | **0.64** | 0.34 | 0.94 | 0.26 |  | $403 | $3,140 | $3,802 | 0.11 | 1.06 | 48% | $1.74 | 1,808 | 232 | 13 | 28 | 1 | 16 min |
| 29 | [ATS Strategy 130 Optimized][Strategy130Optimized-MNQ] *(one setting)* | **passed** | **0.61** | 0.44 | 0.78 | 0.48 |  | $166 | $1,294 | $509 | 0.33 | 1.22 | 47% | $6.38 | 203 | 26 | 7 | 67 | 2 | 7 min |
| 30 | [ATS Strategy 120a Optimized][Strategy120aOptimized-MNQ] *(one setting)* | **passed** | **0.59** | 0.47 | 0.70 | 0.13 |  | $2,399 | $18,710 | $10,141 | 0.24 | 1.07 | 57% | $7.95 | 2,353 | 302 | 11 | 439 | 1 | 60 min |
| 31 | [ATS Strategy 3 Enhanced (July) Optimized][Strategy3EnhJulyOptimized-MNQ] *(one setting)* | **passed** | **0.47** | 0.41 | 0.53 | 0.70 |  | $2,074 | $16,170 | $10,148 | 0.20 | 1.07 | 44% | $6.09 | 2,654 | 340 | 12 | 283 | 1 | 47 min |
| 32 | [ATS Strategy 120a Enhanced Optimized][Strategy120aEnhOptimized-MNQ] *(one setting)* | **passed** | **0.31** | 0.21 | 0.41 | 0.01 |  | $967 | $7,538 | $10,251 | 0.09 | 1.04 | 57% | $3.85 | 1,958 | 251 | 7 | 300 | 1 | 60 min |
| 33 | [ATS Strategy 2 Enhanced Optimized][Strategy2EnhancedOptimized-MNQ] *(one setting)* | **passed** | **0.15** | 0.26 | 0.04 | 0.46 |  | $125 | $973 | $1,175 | 0.11 | 1.09 | 76% | $2.26 | 431 | 55 | 3 | 61 | 1 | 75 min |
| 34 | [ATS Strategy 184 (published rules)][Strategy184PortfolioMomentum8-MNQ] | **passed** | **0.08** | 0.11 | 0.06 | 0.38 |  | $253 | $1,971 | $5,785 | 0.04 | 1.03 | 51% | $2.61 | 756 | 97 | 10 | 229 | 3 | 60 min |
| 35 | OrderFlox MORB V1 | failed the test over time | **1.42** | 0.81 | 2.02 | -0.16 | 0.47 | $1,730 | $13,493 | $5,716 | 0.30 | 1.11 | 39% | $3.72 | 3,623 | 465 | 22 | 89 | 2 | 1 min |
| 36 | OrderFlox MORB V1 Optimized *(one setting)* | failed the test over time | **1.42** | 0.81 | 2.02 | -0.18 | 0.74 | $1,729 | $13,486 | $5,717 | 0.30 | 1.11 | 39% | $3.72 | 3,623 | 465 | 22 | 89 | 2 | 1 min |
| 37 | OrderFlox MORB V2 | failed the test over time | **1.35** | 0.71 | 1.99 | -0.75 | 0.70 | $1,467 | $11,438 | $6,378 | 0.23 | 1.10 | 36% | $3.15 | 3,636 | 466 | 23 | 85 | 2 | 1 min |
| 38 | OrderFlox MORB V2 Optimized *(one setting)* | failed the test over time | **0.90** | 0.36 | 1.44 | -0.29 |  | $1,101 | $8,588 | $10,277 | 0.11 | 1.05 | 27% | $2.46 | 3,485 | 447 | 25 | 169 | 2 | 1 min |
| 39 | ATS Strategy 287 (published rules) | failed the test over time | **0.58** | 0.36 | 0.80 | -0.32 |  | $1,758 | $13,711 | $8,750 | 0.20 | 1.08 | 43% | $7.47 | 1,836 | 235 | 12 | 380 | 3 | 60 min |
| 40 | NinjaBot Volatility Optimized Hold-Limited *(one setting)* | loses money | **0.56** | -0.04 | 1.17 | -0.36 |  | -$119 | -$929 | $16,530 | -0.01 | 1.00 | 75% | -$0.15 | 6,300 | 808 | 8 | 24 | 15 | 5 min |
| 41 | ATS Strategy 120c Optimized *(one setting)* *(standard fills)* | loses money | **0.40** | -0.17 | 0.96 | -0.84 |  | -$764 | -$5,959 | $25,395 | -0.03 | 0.97 | 50% | -$2.53 | 2,352 | 302 | 13 | 273 | 2 | 100 min |
| 42 | ATS Strategy 223 (published rules) | failed the test over time | **0.36** | 0.23 | 0.48 | -0.02 |  | $207 | $1,615 | $2,222 | 0.09 | 1.15 | 46% | $4.16 | 388 | 50 | 10 | 48 | 3 | 1 min |
| 43 | ATS Strategy 120b Optimized *(one setting)* *(standard fills)* | failed the test over time | **0.30** | 0.06 | 0.53 | -0.18 |  | $180 | $1,401 | $8,440 | 0.02 | 1.01 | 55% | $1.15 | 1,221 | 157 | 6 | 279 | 2 | 80 min |
| 44 | NinjaBot Impulse *(one setting)* | loses money | **0.25** | -0.19 | 0.70 | -0.38 |  | -$162 | -$1,260 | $3,482 | -0.05 | 0.97 | 81% | -$0.55 | 2,286 | 293 | 5 | 37 | 2 | 5 min |
| 45 | ATS Strategy 5 Enhanced Optimized *(one setting)* | failed the test over time | **0.24** | 0.03 | 0.45 | -0.57 |  | $64 | $496 | $6,196 | 0.01 | 1.01 | 22% | $0.45 | 1,095 | 140 | 30 | 172 | 2 | 22 min |
| 46 | NinjaBot Range | loses money | **0.20** | -0.32 | 0.72 |  |  | -$445 | -$3,471 | $9,301 | -0.05 | 0.96 | 50% | -$1.22 | 2,837 | 364 | 11 | 69 | 2 | 5 min |
| 47 | ATS Strategy 185 (published rules) | failed the test over time | **0.19** | 0.15 | 0.24 | -0.71 |  | $470 | $3,666 | $5,378 | 0.09 | 1.07 | 47% | $7.67 | 478 | 61 | 9 | 549 | 3 | 60 min |
| 48 | NinjaBot Volatility | loses money | **0.08** | -0.10 | 0.26 |  | -0.71 | -$157 | -$1,223 | $6,121 | -0.03 | 0.98 | 72% | -$0.64 | 1,897 | 243 | 7 | 16 | 36 | 5 min |
| 49 | ATS Strategy 4455 Optimized *(one setting)* | loses money | **0.08** | -0.05 | 0.20 | -0.13 |  | -$44 | -$342 | $2,475 | -0.02 | 0.96 | 79% | -$1.31 | 262 | 34 | 3 | 347 | 2 | 22 min |
| 50 | ATS Strategy 182 (published rules) | loses money | **-0.22** | -0.22 | -0.22 |  |  | -$582 | -$4,540 | $8,512 | -0.07 | 0.94 | 49% | -$3.75 | 1,210 | 155 | 12 | 156 | 3 | 60 min |
| 51 | ATS Strategy 3 Enhanced Optimized | loses money | **-0.29** | -0.48 | -0.10 |  |  | -$856 | -$6,676 | $7,782 | -0.11 | 0.96 | 44% | -$1.31 | 5,095 | 653 | 17 | 73 | 1 | 135 min |
| 52 | ATS Strategy 112 Optimized | loses money | **-0.64** | -0.40 | -0.88 |  |  | -$282 | -$2,196 | $2,913 | -0.10 | 0.87 | 16% | -$4.51 | 487 | 62 | 21 | 64 | 2 | 8 min |
| 53 | ATS Strategy 101v2 Optimized | loses money | **-0.70** | -0.70 | -0.71 |  |  | -$196 | -$1,528 | $2,091 | -0.09 | 0.82 | 25% | -$3.01 | 507 | 65 | 17 | 12 | 3 | 90 min |
| 54 | ATS Strategy 292 (published rules) | loses money | **-2.66** | -3.01 | -2.32 |  |  | -$4,310 | -$33,605 | $34,037 | -0.13 | 0.78 | 31% | -$3.05 | 11,034 | 1,415 | 22 | 6 | 2 | 1 min |
| 55 | ATS Strategy 133 Optimized *(one setting)* | loses money | **-3.18** | -3.25 | -3.10 | -2.46 | 3.69 | -$536 | -$4,176 | $4,197 | -0.13 | 0.52 | 9% | -$2.97 | 1,405 | 180 | 37 | 2 | 3 | 124 min |

## ZN

10-Year T-Note. Capital for one contract: $6,188 (three times the initial margin of 8 December). 55 strategies ranked, none passed.

| # | Strategy | Result | Score | Sharpe, all years | Sharpe since 2024 | Test over time, 2021 to 2024 | Net a year | Net, all years | Largest drawdown | Calmar | Profit factor | Winners | Average trade | Trades | Trades a year | Longest losing streak | Minutes held, average | Size limit, one order | Bars |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | [ATS Strategy 4 Enhanced Optimized][Strategy4EnhancedOptimized-ZN] | loses money | **-0.48** | -0.53 | -0.43 | -0.82 | -$1,109 | -$8,630 | $9,947 | -0.11 | 0.78 | 41% | -$30.82 | 280 | 36 | 9 | 622 | 1 | 55 min |
| 2 | ATS Strategy 159 Optimized | loses money | **-0.60** | -1.19 | 0.00 | -0.66 | -$994 | -$7,737 | $8,748 | -0.11 | 0.41 | 20% | -$38.49 | 201 | 26 | 25 | 126 | 0 | 8 min |
| 3 | ATS Strategy 4455 Optimized | loses money | **-0.70** | -0.58 | -0.82 | -0.33 | -$762 | -$5,930 | $6,423 | -0.12 | 0.64 | 49% | -$36.38 | 163 | 21 | 5 | 869 | 0 | 22 min |
| 4 | ATS Strategy 134 Optimized | loses money | **-0.81** | -0.89 | -0.72 |  | -$1,299 | -$10,108 | $10,108 | -0.13 | 0.65 | 29% | -$40.27 | 251 | 32 | 13 | 368 | 1 | 21 min |
| 5 | ATS Strategy 101v2 Optimized | loses money | **-0.81** | -0.65 | -0.98 |  | -$774 | -$6,021 | $7,281 | -0.11 | 0.66 | 42% | -$33.83 | 178 | 23 | 7 | 369 | 5 | 90 min |
| 6 | ATS Strategy 223 (published rules) | loses money | **-0.91** | -1.13 | -0.69 |  | -$1,306 | -$10,166 | $11,335 | -0.12 | 0.60 | 36% | -$26.00 | 391 | 50 | 11 | 90 | 5 | 1 min |
| 7 | OrderFlox PressureFlow | loses money | **-1.00** | -0.99 | -1.02 |  | -$977 | -$7,603 | $9,459 | -0.10 | 0.57 | 38% | -$43.44 | 175 | 22 | 8 | 220 | 0 | 1 min |
| 8 | OrderFlox PressureFlow Optimized | loses money | **-1.03** | -0.96 | -1.09 |  | -$682 | -$5,310 | $7,106 | -0.10 | 0.61 | 33% | -$29.50 | 180 | 23 | 12 | 86 | 8 | 1 min |
| 9 | NinjaBot Impulse Optimized | loses money | **-1.27** | -0.71 | -1.83 |  | -$2,402 | -$18,690 | $20,048 | -0.12 | 0.86 | 44% | -$17.05 | 1,096 | 141 | 10 | 402 | 2 | 5 min |
| 10 | OrderFlox VBreak1 | loses money | **-1.41** | -1.32 | -1.50 |  | -$1,943 | -$15,119 | $15,119 | -0.13 | 0.61 | 38% | -$37.89 | 399 | 51 | 14 | 193 | 4 | 1 min |
| 11 | OrderFlox VBreak1 Optimized | loses money | **-1.51** | -1.28 | -1.74 |  | -$1,717 | -$13,360 | $13,360 | -0.13 | 0.61 | 37% | -$35.82 | 373 | 48 | 15 | 153 | 4 | 1 min |
| 12 | ATS Strategy 185 (published rules) | loses money | **-1.75** | -1.33 | -2.16 |  | -$2,476 | -$19,268 | $19,727 | -0.13 | 0.59 | 37% | -$42.63 | 452 | 58 | 9 | 496 | 0 | 60 min |
| 13 | NinjaBot Momentum Optimized | loses money | **-1.76** | -1.94 | -1.57 |  | -$2,633 | -$20,486 | $21,001 | -0.13 | 0.59 | 39% | -$28.81 | 711 | 91 | 11 | 50 | 14 | 15 min |
| 14 | NinjaBot Trend Optimized | loses money | **-1.95** | -1.94 | -1.95 |  | -$2,953 | -$22,980 | $23,413 | -0.13 | 0.57 | 39% | -$31.18 | 737 | 95 | 12 | 55 | 14 | 15 min |
| 15 | ATS Strategy 2 Enhanced Optimized | loses money | **-1.96** | -2.08 | -1.85 |  | -$1,509 | -$11,741 | $11,815 | -0.13 | 0.53 | 45% | -$28.64 | 410 | 53 | 9 | 92 | 1 | 75 min |
| 16 | ATS Strategy 5 Enhanced Optimized | loses money | **-2.11** | -2.02 | -2.20 |  | -$6,422 | -$49,972 | $50,241 | -0.13 | 0.64 | 27% | -$36.66 | 1,363 | 175 | 22 | 237 | 0 | 22 min |
| 17 | ATS Strategy 287 (published rules) | loses money | **-2.15** | -1.65 | -2.64 |  | -$5,557 | -$43,240 | $43,859 | -0.13 | 0.72 | 35% | -$22.46 | 1,925 | 247 | 18 | 363 | 0 | 60 min |
| 18 | OrderFlox MORB V2 Overnight Optimized | loses money | **-2.22** | -1.85 | -2.59 |  | -$3,370 | -$26,226 | $27,248 | -0.12 | 0.66 | 37% | -$29.50 | 889 | 114 | 13 | 171 | 2 | 1 min |
| 19 | ATS Strategy 120b Optimized *(standard fills)* | loses money | **-2.28** | -2.30 | -2.26 |  | -$5,987 | -$46,589 | $48,478 | -0.12 | 0.58 | 59% | -$38.82 | 1,200 | 154 | 7 | 225 | 0 | 80 min |
| 20 | ATS Strategy 120a Enhanced Optimized | loses money | **-2.34** | -2.60 | -2.08 |  | -$12,006 | -$93,429 | $94,337 | -0.13 | 0.66 | 49% | -$47.74 | 1,957 | 251 | 9 | 343 | 1 | 60 min |
| 21 | ATS Strategy 120c Optimized *(standard fills)* | loses money | **-2.44** | -2.51 | -2.37 |  | -$10,985 | -$85,482 | $88,178 | -0.12 | 0.68 | 49% | -$36.36 | 2,351 | 302 | 19 | 282 | 0 | 100 min |
| 22 | ATS Strategy 120a Optimized | loses money | **-2.44** | -2.30 | -2.58 |  | -$11,866 | -$92,337 | $93,009 | -0.13 | 0.71 | 44% | -$39.36 | 2,346 | 301 | 10 | 588 | 0 | 60 min |
| 23 | ATS Strategy 1 Enhanced Optimized | loses money | **-2.50** | -1.89 | -3.11 |  | -$7,563 | -$58,850 | $61,022 | -0.12 | 0.73 | 34% | -$27.44 | 2,145 | 276 | 14 | 301 | 1 | 28 min |
| 24 | ATS Strategy 3 Enhanced (July) Optimized | loses money | **-2.53** | -2.19 | -2.88 |  | -$10,891 | -$84,754 | $84,754 | -0.13 | 0.72 | 39% | -$31.41 | 2,698 | 347 | 13 | 347 | 3 | 47 min |
| 25 | ATS Strategy 115 Optimized | loses money | **-2.55** | -2.03 | -3.07 |  | -$9,710 | -$75,561 | $76,125 | -0.13 | 0.73 | 40% | -$30.03 | 2,516 | 323 | 14 | 366 | 3 | 60 min |
| 26 | ATS Strategy 184 (published rules) | loses money | **-2.59** | -2.05 | -3.12 |  | -$3,647 | -$28,380 | $28,575 | -0.13 | 0.45 | 32% | -$44.00 | 645 | 83 | 12 | 227 | 0 | 60 min |
| 27 | OrderFlox MORB V1 Overnight Optimized | loses money | **-2.64** | -2.55 | -2.73 |  | -$3,333 | -$25,939 | $25,939 | -0.13 | 0.50 | 26% | -$43.45 | 597 | 77 | 14 | 138 | 0 | 2 min |
| 28 | OrderFlox VORB | loses money | **-2.69** | -2.22 | -3.16 |  | -$6,342 | -$49,351 | $49,893 | -0.13 | 0.67 | 33% | -$32.36 | 1,525 | 196 | 15 | 172 | 4 | 1 min |
| 29 | ATS Strategy 210B Optimized | loses money | **-2.89** | -2.20 | -3.57 |  | -$8,373 | -$65,159 | $65,178 | -0.13 | 0.67 | 34% | -$32.73 | 1,991 | 256 | 11 | 285 | 1 | 60 min |
| 30 | ATS Strategy 210A Optimized | loses money | **-3.29** | -2.65 | -3.93 |  | -$7,788 | -$60,602 | $60,641 | -0.13 | 0.60 | 34% | -$36.71 | 1,651 | 212 | 16 | 230 | 1 | 60 min |
| 31 | NinjaBot Volatility Optimized | loses money | **-3.50** | -3.03 | -3.97 |  | -$8,148 | -$63,409 | $63,889 | -0.13 | 0.61 | 32% | -$33.57 | 1,889 | 243 | 18 | 108 | 4 | 5 min |
| 32 | NinjaBot TS4 Optimized Hold-Limited | loses money | **-3.54** | -2.88 | -4.20 |  | -$6,061 | -$47,162 | $47,517 | -0.13 | 0.58 | 73% | -$24.45 | 1,929 | 248 | 6 | 98 | 1 | 1 min |
| 33 | NinjaBot TS4 Optimized | loses money | **-3.57** | -3.01 | -4.14 |  | -$6,650 | -$51,747 | $51,840 | -0.13 | 0.61 | 67% | -$27.76 | 1,864 | 240 | 9 | 99 | 2 | 1 min |
| 34 | ATS Strategy 182 (published rules) | loses money | **-3.64** | -2.94 | -4.34 |  | -$6,228 | -$48,468 | $49,393 | -0.13 | 0.45 | 30% | -$40.22 | 1,205 | 155 | 18 | 186 | 0 | 60 min |
| 35 | NinjaBot Volatility Optimized Hold-Limited | loses money | **-3.64** | -3.75 | -3.54 |  | -$9,283 | -$72,237 | $72,237 | -0.13 | 0.49 | 50% | -$37.24 | 1,940 | 249 | 9 | 35 | 15 | 5 min |
| 36 | NinjaBot Volatility | loses money | **-3.72** | -3.69 | -3.75 |  | -$8,669 | -$67,464 | $67,464 | -0.13 | 0.47 | 44% | -$36.67 | 1,840 | 236 | 13 | 29 | 15 | 5 min |
| 37 | OrderFlox VORB Optimized | loses money | **-3.90** | -3.81 | -4.00 |  | -$7,275 | -$56,609 | $56,921 | -0.13 | 0.51 | 25% | -$38.25 | 1,480 | 190 | 31 | 98 | 4 | 1 min |
| 38 | ATS Strategy 112 Optimized | loses money | **-3.96** | -4.42 | -3.50 |  | -$1,268 | -$9,865 | $9,993 | -0.13 | 0.13 | 5% | -$34.73 | 284 | 36 | 98 | 8 | 0 | 8 min |
| 39 | NinjaBot Range Optimized | loses money | **-4.07** | -3.72 | -4.42 |  | -$5,184 | -$40,341 | $40,582 | -0.13 | 0.46 | 57% | -$34.16 | 1,181 | 152 | 9 | 153 | 0 | 5 min |
| 40 | ATS Strategy 130 Optimized | loses money | **-4.13** | -4.01 | -4.26 |  | -$1,076 | -$8,374 | $8,374 | -0.13 | 0.06 | 11% | -$43.61 | 192 | 25 | 21 | 11 | 4 | 7 min |
| 41 | NinjaBot Momentum | loses money | **-4.58** | -4.67 | -4.49 |  | -$4,671 | -$36,347 | $36,491 | -0.13 | 0.38 | 35% | -$38.71 | 939 | 121 | 10 | 23 | 9 | 15 min |
| 42 | ATS Strategy 131 Optimized | loses money | **-5.32** | -5.54 | -5.10 |  | -$3,243 | -$25,233 | $25,233 | -0.13 | 0.14 | 15% | -$37.83 | 667 | 86 | 34 | 18 | 0 | 16 min |
| 43 | OrderFlox VBreak2 Optimized | loses money | **-5.76** | -6.02 | -5.50 |  | -$5,334 | -$41,511 | $41,511 | -0.13 | 0.21 | 10% | -$35.88 | 1,157 | 149 | 37 | 20 | 5 | 1 min |
| 44 | NinjaBot Trend | loses money | **-6.03** | -6.14 | -5.91 |  | -$6,067 | -$47,208 | $47,208 | -0.13 | 0.32 | 25% | -$36.62 | 1,289 | 166 | 21 | 20 | 4 | 15 min |
| 45 | NinjaBot Range | loses money | **-7.37** | -7.43 | -7.31 |  | -$13,930 | -$108,400 | $108,505 | -0.13 | 0.31 | 35% | -$42.24 | 2,566 | 330 | 14 | 64 | 0 | 5 min |
| 46 | OrderFlox VBreak2 | loses money | **-7.44** | -7.72 | -7.16 |  | -$9,824 | -$76,446 | $76,481 | -0.13 | 0.27 | 58% | -$32.59 | 2,346 | 301 | 11 | 34 | 4 | 1 min |
| 47 | OrderFlox MORB V2 Optimized | loses money | **-9.81** | -9.08 | -10.53 |  | -$18,754 | -$145,938 | $145,938 | -0.13 | 0.31 | 11% | -$40.40 | 3,612 | 464 | 66 | 61 | 0 | 1 min |
| 48 | NinjaBot Impulse | loses money | **-10.06** | -10.17 | -9.95 |  | -$10,888 | -$84,729 | $84,729 | -0.13 | 0.01 | 2% | -$32.97 | 2,570 | 330 | 221 | 14 | 0 | 5 min |
| 49 | OrderFlox MORB V2 | loses money | **-12.71** | -11.20 | -14.22 |  | -$18,907 | -$147,128 | $147,128 | -0.13 | 0.26 | 9% | -$39.78 | 3,699 | 475 | 87 | 44 | 0 | 1 min |
| 50 | OrderFlox MORB V1 Optimized | loses money | **-13.59** | -12.34 | -14.83 |  | -$18,195 | -$141,588 | $141,588 | -0.13 | 0.23 | 7% | -$37.90 | 3,736 | 480 | 88 | 33 | 0 | 1 min |
| 51 | OrderFlox MORB V1 | loses money | **-13.69** | -12.37 | -15.01 |  | -$18,279 | -$142,245 | $142,245 | -0.13 | 0.23 | 7% | -$37.99 | 3,744 | 481 | 88 | 33 | 0 | 1 min |
| 52 | NinjaBot TS4 | loses money | **-14.35** | -14.44 | -14.26 |  | -$15,440 | -$120,153 | $120,153 | -0.13 | 0.00 | 1% | -$32.74 | 3,670 | 472 | 556 | 7 | 4 | 1 min |
| 53 | ATS Strategy 133 Optimized | loses money | **-16.31** | -15.91 | -16.72 |  | -$6,284 | -$48,899 | $48,899 | -0.13 | 0.00 | 0% | -$39.72 | 1,231 | 158 | 1021 | 2 | 4 | 124 min |
| 54 | ATS Strategy 3 Enhanced Optimized | loses money | **-19.16** | -18.54 | -19.77 |  | -$24,226 | -$188,521 | $188,521 | -0.13 | 0.28 | 35% | -$38.16 | 4,940 | 635 | 19 | 32 | 0 | 135 min |
| 55 | ATS Strategy 292 (published rules) | loses money | **-34.17** | -32.83 | -35.51 |  | -$42,070 | -$327,378 | $327,378 | -0.13 | 0.13 | 10% | -$39.20 | 8,351 | 1,073 | 75 | 6 | 2 | 1 min |

## ZF

5-Year T-Note. Capital for one contract: $4,125 (three times the initial margin of 8 December). 50 strategies ranked, none passed.

| # | Strategy | Result | Score | Sharpe, all years | Sharpe since 2024 | Test over time, 2021 to 2024 | Net a year | Net, all years | Largest drawdown | Calmar | Profit factor | Winners | Average trade | Trades | Trades a year | Longest losing streak | Minutes held, average | Size limit, one order | Bars |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | [ATS Strategy 134 Optimized][Strategy134Optimized-ZF] | failed the test over time | **0.28** | 0.14 | 0.42 | -1.02 | $106 | $823 | $1,704 | 0.06 | 1.08 | 43% | $3.47 | 237 | 30 | 16 | 253 | 6 | 21 min |
| 2 | ATS Strategy 4 Enhanced Optimized | loses money | **-0.37** | -0.39 | -0.35 | -0.46 | -$588 | -$4,571 | $5,721 | -0.10 | 0.85 | 42% | -$12.09 | 378 | 49 | 10 | 562 | 0 | 55 min |
| 3 | ATS Strategy 223 (published rules) | loses money | **-0.63** | -0.80 | -0.46 |  | -$692 | -$5,384 | $6,509 | -0.11 | 0.68 | 39% | -$13.77 | 391 | 50 | 9 | 90 | 5 | 1 min |
| 4 | ATS Strategy 101v2 Optimized | loses money | **-0.67** | -0.52 | -0.83 | -0.93 | -$382 | -$2,971 | $4,386 | -0.09 | 0.74 | 46% | -$15.16 | 196 | 25 | 12 | 358 | 5 | 90 min |
| 5 | OrderFlox PressureFlow | loses money | **-0.69** | -0.47 | -0.91 |  | -$272 | -$2,115 | $2,824 | -0.10 | 0.76 | 42% | -$12.82 | 165 | 21 | 7 | 162 | 0 | 1 min |
| 6 | ATS Strategy 4455 Optimized | loses money | **-0.75** | -0.53 | -0.97 |  | -$121 | -$940 | $1,086 | -0.11 | 0.46 | 93% | -$5.31 | 177 | 23 | 2 | 218 | 0 | 22 min |
| 7 | NinjaBot Impulse Optimized | loses money | **-1.12** | -0.72 | -1.51 |  | -$1,298 | -$10,098 | $10,450 | -0.12 | 0.82 | 45% | -$13.97 | 723 | 93 | 8 | 391 | 3 | 5 min |
| 8 | ATS Strategy 5 Enhanced Optimized | loses money | **-1.38** | -1.32 | -1.44 |  | -$2,340 | -$18,203 | $18,301 | -0.13 | 0.72 | 29% | -$15.73 | 1,157 | 149 | 17 | 243 | 1 | 22 min |
| 9 | ATS Strategy 287 (published rules) | loses money | **-1.42** | -1.11 | -1.73 |  | -$2,526 | -$19,643 | $21,188 | -0.12 | 0.80 | 38% | -$10.12 | 1,941 | 250 | 17 | 370 | 0 | 60 min |
| 10 | ATS Strategy 2 Enhanced Optimized | loses money | **-1.45** | -1.73 | -1.16 |  | -$790 | -$6,148 | $6,238 | -0.13 | 0.58 | 46% | -$15.33 | 401 | 52 | 7 | 110 | 2 | 75 min |
| 11 | NinjaBot Momentum Optimized | loses money | **-1.67** | -1.50 | -1.83 |  | -$677 | -$5,262 | $5,302 | -0.13 | 0.58 | 36% | -$12.80 | 411 | 53 | 11 | 18 | 8 | 15 min |
| 12 | ATS Strategy 185 (published rules) | loses money | **-1.70** | -1.37 | -2.03 |  | -$1,864 | -$14,499 | $14,954 | -0.12 | 0.57 | 38% | -$28.71 | 505 | 65 | 14 | 522 | 0 | 60 min |
| 13 | ATS Strategy 159 Optimized | loses money | **-1.77** | -1.79 | -1.75 |  | -$2,003 | -$15,578 | $16,220 | -0.12 | 0.45 | 24% | -$25.05 | 622 | 80 | 28 | 166 | 0 | 8 min |
| 14 | OrderFlox PressureFlow Optimized | loses money | **-1.88** | -1.91 | -1.84 |  | -$1,665 | -$12,953 | $13,971 | -0.12 | 0.60 | 35% | -$20.76 | 624 | 80 | 15 | 127 | 5 | 1 min |
| 15 | NinjaBot Trend Optimized | loses money | **-1.93** | -1.98 | -1.88 |  | -$2,321 | -$18,053 | $18,297 | -0.13 | 0.60 | 39% | -$18.90 | 955 | 123 | 11 | 58 | 8 | 15 min |
| 16 | ATS Strategy 1 Enhanced Optimized | loses money | **-1.93** | -1.55 | -2.31 |  | -$2,883 | -$22,423 | $24,567 | -0.12 | 0.68 | 34% | -$20.74 | 1,081 | 139 | 16 | 290 | 1 | 28 min |
| 17 | OrderFlox VBreak1 | loses money | **-1.96** | -1.59 | -2.33 |  | -$2,036 | -$15,833 | $16,401 | -0.12 | 0.64 | 39% | -$23.11 | 685 | 88 | 11 | 204 | 4 | 1 min |
| 18 | ATS Strategy 115 Optimized | loses money | **-1.98** | -1.60 | -2.35 |  | -$4,392 | -$34,162 | $34,308 | -0.13 | 0.76 | 42% | -$15.29 | 2,235 | 287 | 14 | 360 | 3 | 60 min |
| 19 | OrderFlox VBreak1 Optimized | loses money | **-2.05** | -1.50 | -2.60 |  | -$1,734 | -$13,484 | $13,550 | -0.13 | 0.64 | 37% | -$21.61 | 624 | 80 | 16 | 161 | 4 | 1 min |
| 20 | ATS Strategy 120a Enhanced Optimized | loses money | **-2.12** | -2.36 | -1.88 |  | -$7,104 | -$55,252 | $55,897 | -0.13 | 0.68 | 46% | -$28.22 | 1,958 | 252 | 10 | 367 | 2 | 60 min |
| 21 | ATS Strategy 3 Enhanced (July) Optimized | loses money | **-2.18** | -1.91 | -2.45 |  | -$6,016 | -$46,792 | $46,792 | -0.13 | 0.75 | 40% | -$17.46 | 2,680 | 345 | 11 | 349 | 3 | 47 min |
| 22 | OrderFlox MORB V2 Overnight Optimized | loses money | **-2.27** | -1.63 | -2.92 |  | -$1,714 | -$13,329 | $14,016 | -0.12 | 0.67 | 38% | -$16.18 | 824 | 106 | 12 | 168 | 1 | 1 min |
| 23 | ATS Strategy 184 (published rules) | loses money | **-2.29** | -1.78 | -2.80 |  | -$1,946 | -$15,132 | $15,239 | -0.13 | 0.52 | 36% | -$25.56 | 592 | 76 | 18 | 300 | 0 | 60 min |
| 24 | OrderFlox VORB | loses money | **-2.34** | -1.74 | -2.94 |  | -$2,836 | -$22,059 | $22,126 | -0.13 | 0.70 | 34% | -$17.05 | 1,294 | 166 | 14 | 155 | 4 | 1 min |
| 25 | ATS Strategy 120a Optimized | loses money | **-2.37** | -2.53 | -2.21 |  | -$7,980 | -$62,070 | $62,353 | -0.13 | 0.69 | 44% | -$26.44 | 2,348 | 302 | 12 | 504 | 0 | 60 min |
| 26 | OrderFlox MORB V1 Overnight Optimized | loses money | **-2.45** | -2.25 | -2.64 |  | -$1,951 | -$15,173 | $15,173 | -0.13 | 0.52 | 28% | -$24.63 | 616 | 79 | 17 | 142 | 0 | 2 min |
| 27 | NinjaBot Volatility Optimized Hold-Limited | loses money | **-2.80** | -2.91 | -2.69 |  | -$4,817 | -$37,463 | $37,554 | -0.13 | 0.56 | 52% | -$19.28 | 1,943 | 250 | 12 | 31 | 9 | 5 min |
| 28 | ATS Strategy 210B Optimized | loses money | **-2.91** | -2.47 | -3.35 |  | -$6,368 | -$49,531 | $49,590 | -0.13 | 0.66 | 36% | -$20.93 | 2,367 | 304 | 15 | 274 | 1 | 60 min |
| 29 | NinjaBot TS4 Optimized Hold-Limited | loses money | **-2.94** | -2.46 | -3.42 |  | -$3,268 | -$25,419 | $25,452 | -0.13 | 0.63 | 73% | -$13.29 | 1,912 | 246 | 7 | 104 | 2 | 1 min |
| 30 | OrderFlox VORB Optimized | loses money | **-3.03** | -2.74 | -3.32 |  | -$2,966 | -$23,069 | $23,334 | -0.13 | 0.58 | 26% | -$18.46 | 1,250 | 161 | 18 | 86 | 4 | 1 min |
| 31 | NinjaBot Volatility | loses money | **-3.06** | -3.17 | -2.94 |  | -$4,889 | -$38,025 | $38,029 | -0.13 | 0.47 | 47% | -$20.68 | 1,839 | 236 | 12 | 24 | 9 | 5 min |
| 32 | NinjaBot Volatility Optimized | loses money | **-3.09** | -2.66 | -3.52 |  | -$4,550 | -$35,388 | $35,713 | -0.13 | 0.63 | 31% | -$19.04 | 1,859 | 239 | 18 | 108 | 5 | 5 min |
| 33 | NinjaBot TS4 Optimized | loses money | **-3.22** | -2.72 | -3.72 |  | -$3,864 | -$30,052 | $30,052 | -0.13 | 0.64 | 66% | -$16.30 | 1,844 | 237 | 9 | 108 | 2 | 1 min |
| 34 | ATS Strategy 182 (published rules) | loses money | **-3.24** | -2.68 | -3.79 |  | -$2,841 | -$22,094 | $22,536 | -0.13 | 0.47 | 33% | -$20.33 | 1,087 | 140 | 11 | 123 | 0 | 60 min |
| 35 | ATS Strategy 130 Optimized | loses money | **-3.26** | -3.56 | -2.96 |  | -$631 | -$4,911 | $4,911 | -0.13 | 0.12 | 19% | -$26.40 | 186 | 24 | 17 | 25 | 3 | 7 min |
| 36 | ATS Strategy 210A Optimized | loses money | **-3.39** | -2.87 | -3.91 |  | -$7,066 | -$54,959 | $55,010 | -0.13 | 0.63 | 32% | -$22.19 | 2,477 | 318 | 17 | 240 | 0 | 60 min |
| 37 | ATS Strategy 112 Optimized | loses money | **-3.59** | -3.62 | -3.56 |  | -$526 | -$4,092 | $4,092 | -0.13 | 0.13 | 3% | -$19.12 | 214 | 28 | 66 | 14 | 0 | 8 min |
| 38 | NinjaBot Momentum | loses money | **-3.83** | -3.89 | -3.77 |  | -$2,554 | -$19,866 | $19,950 | -0.13 | 0.44 | 37% | -$20.80 | 955 | 123 | 25 | 30 | 8 | 15 min |
| 39 | NinjaBot Range Optimized | loses money | **-4.79** | -4.44 | -5.13 |  | -$4,558 | -$35,453 | $35,627 | -0.13 | 0.49 | 58% | -$17.27 | 2,053 | 264 | 7 | 127 | 0 | 5 min |
| 40 | ATS Strategy 131 Optimized | loses money | **-5.08** | -5.14 | -5.01 |  | -$1,908 | -$14,838 | $14,838 | -0.13 | 0.17 | 16% | -$20.78 | 714 | 92 | 58 | 18 | 0 | 16 min |
| 41 | OrderFlox VBreak2 Optimized | loses money | **-5.18** | -5.28 | -5.08 |  | -$3,089 | -$24,025 | $24,025 | -0.13 | 0.27 | 39% | -$21.55 | 1,115 | 143 | 15 | 35 | 4 | 1 min |
| 42 | NinjaBot Trend | loses money | **-5.61** | -5.81 | -5.41 |  | -$3,402 | -$26,463 | $26,495 | -0.13 | 0.35 | 29% | -$19.81 | 1,336 | 172 | 19 | 20 | 5 | 15 min |
| 43 | OrderFlox VBreak2 | loses money | **-6.66** | -6.71 | -6.60 |  | -$5,302 | -$41,239 | $41,275 | -0.13 | 0.34 | 55% | -$18.69 | 2,207 | 284 | 9 | 43 | 4 | 1 min |
| 44 | OrderFlox MORB V2 Optimized | loses money | **-9.56** | -8.61 | -10.51 |  | -$5,504 | -$42,812 | $42,907 | -0.13 | 0.20 | 5% | -$21.90 | 1,955 | 251 | 145 | 37 | 0 | 1 min |
| 45 | OrderFlox MORB V2 | loses money | **-13.14** | -11.09 | -15.19 |  | -$5,246 | -$40,801 | $41,049 | -0.13 | 0.14 | 4% | -$20.95 | 1,948 | 250 | 153 | 22 | 0 | 1 min |
| 46 | NinjaBot TS4 | loses money | **-13.37** | -13.62 | -13.13 |  | -$8,629 | -$67,116 | $67,116 | -0.13 | 0.04 | 20% | -$18.13 | 3,702 | 476 | 23 | 9 | 4 | 1 min |
| 47 | ATS Strategy 3 Enhanced Optimized | loses money | **-13.57** | -14.10 | -13.03 |  | -$8,606 | -$66,935 | $66,939 | -0.13 | 0.36 | 39% | -$19.51 | 3,430 | 441 | 15 | 50 | 0 | 135 min |
| 48 | ATS Strategy 133 Optimized | loses money | **-16.54** | -16.13 | -16.96 |  | -$3,346 | -$26,022 | $26,022 | -0.13 | 0.00 | 0% | -$21.14 | 1,231 | 158 | 421 | 1 | 5 | 124 min |
| 49 | OrderFlox MORB V1 | loses money | **-16.89** | -14.68 | -19.10 |  | -$5,224 | -$40,633 | $40,633 | -0.13 | 0.07 | 2% | -$20.85 | 1,949 | 251 | 206 | 12 | 0 | 1 min |
| 50 | OrderFlox MORB V1 Optimized | loses money | **-16.91** | -14.72 | -19.10 |  | -$5,225 | -$40,637 | $40,637 | -0.13 | 0.07 | 2% | -$20.86 | 1,948 | 250 | 206 | 12 | 0 | 1 min |

Not ranked: ATS Strategy 120b Optimized, ATS Strategy 120c Optimized and NinjaBot Impulse (no setting trades at least 20 times a year). ATS Strategy 292 (published rules) (every setting closed trades outside the trading hours of its day, so no run counts). NinjaBot Range (lost money in the first search, no valid accurate run: the strategy's scheduled exit did not fill in time (missing one-minute bars), so the accurate run does not count).

## ZT

2-Year T-Note. Capital for one contract: $3,960 (three times the initial margin of 8 December). 54 strategies ranked, none passed.

| # | Strategy | Result | Score | Sharpe, all years | Sharpe since 2024 | Test over time, 2021 to 2024 | Net a year | Net, all years | Largest drawdown | Calmar | Profit factor | Winners | Average trade | Trades | Trades a year | Longest losing streak | Minutes held, average | Size limit, one order | Bars |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | [ATS Strategy 101v2 Optimized][Strategy101v2Optimized-ZT] | failed the test over time | **-0.05** | 0.13 | -0.24 | -0.11 | $86 | $671 | $1,491 | 0.06 | 1.08 | 47% | $3.04 | 221 | 28 | 11 | 384 | 1 | 90 min |
| 2 | ATS Strategy 4 Enhanced Optimized | loses money | **-0.05** | -0.43 | 0.32 | -1.14 | -$529 | -$4,114 | $6,474 | -0.08 | 0.83 | 39% | -$11.99 | 343 | 44 | 15 | 613 | 0 | 55 min |
| 3 | ATS Strategy 4455 Optimized | loses money | **-0.09** | -0.33 | 0.15 | -1.07 | -$405 | -$3,149 | $5,738 | -0.07 | 0.80 | 44% | -$18.52 | 170 | 22 | 9 | 1,260 | 0 | 22 min |
| 4 | ATS Strategy 134 Optimized | loses money | **-0.26** | -0.37 | -0.14 |  | -$606 | -$4,719 | $6,106 | -0.10 | 0.87 | 32% | -$7.59 | 622 | 80 | 16 | 445 | 0 | 21 min |
| 5 | ATS Strategy 223 (published rules) | loses money | **-0.54** | -0.91 | -0.16 |  | -$788 | -$6,131 | $7,282 | -0.11 | 0.62 | 37% | -$15.72 | 390 | 50 | 15 | 150 | 1 | 1 min |
| 6 | OrderFlox PressureFlow | loses money | **-0.56** | -0.29 | -0.83 |  | -$144 | -$1,121 | $1,914 | -0.08 | 0.84 | 42% | -$7.09 | 158 | 20 | 7 | 172 | 0 | 1 min |
| 7 | OrderFlox PressureFlow Optimized | loses money | **-0.91** | -1.09 | -0.72 |  | -$400 | -$3,111 | $3,317 | -0.12 | 0.56 | 32% | -$17.00 | 183 | 24 | 22 | 107 | 2 | 1 min |
| 8 | NinjaBot Impulse Optimized | loses money | **-1.02** | -0.72 | -1.31 |  | -$978 | -$7,614 | $7,760 | -0.13 | 0.81 | 39% | -$10.53 | 723 | 93 | 28 | 362 | 1 | 5 min |
| 9 | OrderFlox MORB V1 Overnight Optimized | loses money | **-1.40** | -1.92 | -0.88 |  | -$1,065 | -$8,284 | $8,793 | -0.12 | 0.48 | 30% | -$22.51 | 368 | 47 | 13 | 204 | 0 | 2 min |
| 10 | ATS Strategy 159 Optimized | loses money | **-1.43** | -1.17 | -1.68 |  | -$819 | -$6,376 | $6,376 | -0.13 | 0.49 | 24% | -$17.86 | 357 | 46 | 23 | 175 | 0 | 8 min |
| 11 | ATS Strategy 287 (published rules) | loses money | **-1.68** | -1.29 | -2.07 |  | -$2,703 | -$21,034 | $22,286 | -0.12 | 0.76 | 36% | -$10.85 | 1,939 | 249 | 14 | 399 | 0 | 60 min |
| 12 | ATS Strategy 185 (published rules) | loses money | **-1.99** | -1.63 | -2.35 |  | -$1,918 | -$14,929 | $14,929 | -0.13 | 0.49 | 37% | -$29.56 | 505 | 65 | 11 | 522 | 0 | 60 min |
| 13 | NinjaBot Momentum Optimized | loses money | **-2.07** | -2.05 | -2.10 |  | -$867 | -$6,747 | $6,794 | -0.13 | 0.44 | 28% | -$16.42 | 411 | 53 | 34 | 19 | 6 | 15 min |
| 14 | OrderFlox VORB | loses money | **-2.07** | -1.55 | -2.60 |  | -$1,790 | -$13,931 | $14,032 | -0.13 | 0.64 | 33% | -$19.35 | 720 | 93 | 17 | 130 | 1 | 1 min |
| 15 | OrderFlox VBreak1 | loses money | **-2.10** | -2.05 | -2.15 |  | -$2,362 | -$18,383 | $18,706 | -0.13 | 0.60 | 35% | -$21.33 | 862 | 111 | 20 | 215 | 2 | 1 min |
| 16 | OrderFlox VBreak1 Optimized | loses money | **-2.17** | -2.00 | -2.33 |  | -$1,724 | -$13,419 | $13,800 | -0.12 | 0.56 | 33% | -$22.44 | 598 | 77 | 13 | 189 | 1 | 1 min |
| 17 | ATS Strategy 115 Optimized | loses money | **-2.18** | -1.92 | -2.44 |  | -$4,871 | -$37,904 | $38,870 | -0.13 | 0.71 | 38% | -$16.07 | 2,358 | 303 | 24 | 391 | 1 | 60 min |
| 18 | ATS Strategy 1 Enhanced Optimized | loses money | **-2.26** | -2.02 | -2.50 |  | -$3,271 | -$25,457 | $25,718 | -0.13 | 0.58 | 27% | -$22.31 | 1,141 | 147 | 29 | 268 | 0 | 28 min |
| 19 | ATS Strategy 5 Enhanced Optimized | loses money | **-2.47** | -2.39 | -2.55 |  | -$3,242 | -$25,225 | $25,257 | -0.13 | 0.54 | 22% | -$21.69 | 1,163 | 149 | 24 | 227 | 0 | 22 min |
| 20 | OrderFlox VORB Optimized | loses money | **-2.53** | -2.00 | -3.07 |  | -$1,547 | -$12,035 | $12,035 | -0.13 | 0.57 | 26% | -$17.80 | 676 | 87 | 22 | 77 | 2 | 1 min |
| 21 | ATS Strategy 184 (published rules) | loses money | **-2.55** | -2.01 | -3.09 |  | -$1,833 | -$14,260 | $14,260 | -0.13 | 0.47 | 31% | -$24.05 | 593 | 76 | 14 | 300 | 0 | 60 min |
| 22 | ATS Strategy 2 Enhanced Optimized | loses money | **-2.57** | -2.58 | -2.56 |  | -$829 | -$6,455 | $6,455 | -0.13 | 0.38 | 38% | -$20.11 | 321 | 41 | 12 | 137 | 0 | 75 min |
| 23 | ATS Strategy 120c Optimized *(standard fills)* | loses money | **-2.59** | -2.54 | -2.65 |  | -$6,247 | -$48,609 | $49,333 | -0.13 | 0.65 | 40% | -$20.70 | 2,348 | 302 | 22 | 326 | 0 | 100 min |
| 24 | OrderFlox MORB V2 Overnight Optimized | loses money | **-2.62** | -2.48 | -2.77 |  | -$3,390 | -$26,382 | $26,382 | -0.13 | 0.63 | 32% | -$17.31 | 1,524 | 196 | 24 | 184 | 0 | 1 min |
| 25 | ATS Strategy 120a Enhanced Optimized | loses money | **-2.67** | -2.86 | -2.47 |  | -$6,908 | -$53,756 | $53,999 | -0.13 | 0.61 | 41% | -$27.44 | 1,959 | 252 | 14 | 376 | 0 | 60 min |
| 26 | ATS Strategy 210B Optimized | loses money | **-2.74** | -2.41 | -3.06 |  | -$3,776 | -$29,385 | $29,389 | -0.13 | 0.60 | 33% | -$19.03 | 1,544 | 198 | 29 | 248 | 0 | 60 min |
| 27 | NinjaBot Volatility | loses money | **-2.76** | -2.82 | -2.70 |  | -$3,881 | -$30,200 | $30,226 | -0.13 | 0.52 | 40% | -$16.55 | 1,825 | 235 | 69 | 29 | 6 | 5 min |
| 28 | NinjaBot Volatility Optimized Hold-Limited | loses money | **-2.79** | -2.86 | -2.72 |  | -$4,092 | -$31,841 | $31,846 | -0.13 | 0.53 | 43% | -$16.51 | 1,929 | 248 | 74 | 36 | 6 | 5 min |
| 29 | NinjaBot Trend Optimized | loses money | **-2.85** | -2.26 | -3.44 |  | -$2,000 | -$15,565 | $15,746 | -0.13 | 0.54 | 34% | -$18.23 | 854 | 110 | 18 | 60 | 5 | 15 min |
| 30 | ATS Strategy 120b Optimized *(standard fills)* | loses money | **-2.86** | -2.58 | -3.14 |  | -$4,197 | -$32,661 | $33,174 | -0.13 | 0.52 | 34% | -$28.78 | 1,135 | 146 | 17 | 370 | 0 | 80 min |
| 31 | ATS Strategy 120a Optimized | loses money | **-3.09** | -3.01 | -3.17 |  | -$8,432 | -$65,613 | $65,746 | -0.13 | 0.61 | 40% | -$28.16 | 2,330 | 299 | 17 | 593 | 0 | 60 min |
| 32 | ATS Strategy 210A Optimized | loses money | **-3.20** | -2.76 | -3.65 |  | -$4,356 | -$33,895 | $33,899 | -0.13 | 0.57 | 32% | -$20.27 | 1,672 | 215 | 30 | 223 | 0 | 60 min |
| 33 | ATS Strategy 3 Enhanced (July) Optimized | loses money | **-3.29** | -3.23 | -3.34 |  | -$10,659 | -$82,947 | $82,947 | -0.13 | 0.64 | 26% | -$19.03 | 4,359 | 560 | 36 | 320 | 0 | 47 min |
| 34 | NinjaBot TS4 | loses money | **-3.46** | -6.92 | 0.00 |  | -$2,533 | -$19,711 | $19,711 | -0.13 | 0.00 | 2% | -$18.46 | 1,068 | 137 | 220 | 49 | 0 | 1 min |
| 35 | NinjaBot TS4 Optimized Hold-Limited | loses money | **-3.55** | -3.16 | -3.93 |  | -$3,461 | -$26,936 | $26,945 | -0.13 | 0.53 | 62% | -$14.52 | 1,855 | 238 | 141 | 116 | 1 | 1 min |
| 36 | NinjaBot TS4 Optimized | loses money | **-3.62** | -3.30 | -3.94 |  | -$3,782 | -$29,433 | $29,453 | -0.13 | 0.56 | 58% | -$16.52 | 1,782 | 229 | 141 | 116 | 0 | 1 min |
| 37 | NinjaBot Volatility Optimized | loses money | **-3.64** | -3.41 | -3.86 |  | -$4,551 | -$35,418 | $35,432 | -0.13 | 0.54 | 27% | -$19.17 | 1,848 | 237 | 36 | 107 | 2 | 5 min |
| 38 | ATS Strategy 182 (published rules) | loses money | **-3.87** | -3.11 | -4.63 |  | -$3,447 | -$26,820 | $27,398 | -0.13 | 0.41 | 29% | -$22.17 | 1,210 | 155 | 19 | 157 | 0 | 60 min |
| 39 | ATS Strategy 130 Optimized | loses money | **-3.97** | -3.96 | -3.99 |  | -$565 | -$4,398 | $4,398 | -0.13 | 0.07 | 11% | -$22.79 | 193 | 25 | 31 | 41 | 1 | 7 min |
| 40 | ATS Strategy 112 Optimized | loses money | **-4.02** | -4.16 | -3.88 |  | -$504 | -$3,920 | $3,920 | -0.13 | 0.08 | 3% | -$19.90 | 197 | 25 | 82 | 17 | 0 | 8 min |
| 41 | NinjaBot Momentum | loses money | **-4.58** | -4.61 | -4.55 |  | -$2,449 | -$19,055 | $19,126 | -0.13 | 0.34 | 33% | -$19.77 | 964 | 124 | 39 | 35 | 4 | 15 min |
| 42 | ATS Strategy 131 Optimized | loses money | **-4.80** | -4.68 | -4.92 |  | -$1,370 | -$10,663 | $10,663 | -0.13 | 0.16 | 16% | -$19.71 | 541 | 70 | 63 | 19 | 0 | 16 min |
| 43 | NinjaBot Range Optimized | loses money | **-5.52** | -4.95 | -6.09 |  | -$4,481 | -$34,867 | $35,048 | -0.13 | 0.41 | 55% | -$17.85 | 1,953 | 251 | 9 | 129 | 0 | 5 min |
| 44 | OrderFlox VBreak2 Optimized | loses money | **-5.66** | -5.70 | -5.62 |  | -$2,636 | -$20,517 | $20,517 | -0.13 | 0.22 | 34% | -$19.56 | 1,049 | 135 | 25 | 42 | 2 | 1 min |
| 45 | NinjaBot Trend | loses money | **-7.05** | -7.23 | -6.87 |  | -$3,312 | -$25,774 | $25,809 | -0.13 | 0.24 | 20% | -$21.04 | 1,225 | 157 | 83 | 28 | 2 | 15 min |
| 46 | OrderFlox VBreak2 | loses money | **-7.63** | -7.86 | -7.40 |  | -$4,783 | -$37,218 | $37,230 | -0.13 | 0.21 | 55% | -$17.64 | 2,110 | 271 | 16 | 49 | 1 | 1 min |
| 47 | NinjaBot Impulse | loses money | **-10.41** | -10.29 | -10.53 |  | -$5,449 | -$42,403 | $42,403 | -0.13 | 0.02 | 7% | -$17.70 | 2,396 | 308 | 106 | 40 | 0 | 5 min |
| 48 | OrderFlox MORB V2 Optimized | loses money | **-10.94** | -9.68 | -12.21 |  | -$9,549 | -$74,304 | $74,357 | -0.13 | 0.29 | 10% | -$20.69 | 3,592 | 462 | 245 | 57 | 0 | 1 min |
| 49 | OrderFlox MORB V2 | loses money | **-13.42** | -11.97 | -14.87 |  | -$10,002 | -$77,834 | $77,924 | -0.13 | 0.22 | 9% | -$21.51 | 3,619 | 465 | 195 | 43 | 0 | 1 min |
| 50 | OrderFlox MORB V1 | loses money | **-15.03** | -13.19 | -16.86 |  | -$9,550 | -$74,316 | $74,316 | -0.13 | 0.20 | 7% | -$20.30 | 3,661 | 470 | 329 | 30 | 0 | 1 min |
| 51 | OrderFlox MORB V1 Optimized | loses money | **-15.06** | -13.16 | -16.97 |  | -$9,523 | -$74,103 | $74,103 | -0.13 | 0.20 | 7% | -$20.29 | 3,652 | 469 | 327 | 29 | 0 | 1 min |
| 52 | ATS Strategy 292 (published rules) | loses money | **-15.62** | -15.73 | -15.52 |  | -$13,148 | -$102,312 | $102,312 | -0.13 | 0.13 | 10% | -$20.79 | 4,921 | 632 | 226 | 5 | 1 | 1 min |
| 53 | ATS Strategy 133 Optimized | loses money | **-16.93** | -17.14 | -16.71 |  | -$3,570 | -$27,784 | $27,784 | -0.13 | 0.00 | 1% | -$21.98 | 1,264 | 162 | 323 | 5 | 0 | 124 min |
| 54 | ATS Strategy 3 Enhanced Optimized | loses money | **-17.48** | -17.64 | -17.33 |  | -$8,052 | -$62,655 | $62,655 | -0.13 | 0.27 | 35% | -$19.28 | 3,250 | 418 | 21 | 83 | 0 | 135 min |

Not ranked: NinjaBot Range (lost money in the first search, no valid accurate run: a trade filled after the strategy's own cut-off time (missing one-minute bars), so the accurate run does not count).

## ES

E-mini S&P 500. Capital for one contract: $83,882 (three times the initial margin of 8 December). 55 strategies ranked, 22 passed.

| # | Strategy | Result | Score | Sharpe, all years | Sharpe since 2024 | Test over time, 2021 to 2024 | January choice, 2021 to 2026 | Net a year | Net, all years | Largest drawdown | Calmar | Profit factor | Winners | Average trade | Trades | Trades a year | Longest losing streak | Minutes held, average | Size limit, one order | Bars |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | [OrderFlox PressureFlow Optimized][OpenPressureFlowOptimized-ES] *(one setting)* | **passed** | **1.46** | 1.00 | 1.92 | 1.33 | 0.43 | $8,385 | $65,486 | $15,232 | 0.55 | 1.38 | 47% | $115.49 | 567 | 73 | 8 | 132 | 9 | 1 min |
| 2 | [OrderFlox VORB Optimized][OpenVORBOptimized-ES] *(one setting)* | **passed** | **1.41** | 1.10 | 1.72 | 0.89 | 0.85 | $18,111 | $141,442 | $26,996 | 0.67 | 1.22 | 35% | $80.59 | 1,755 | 225 | 17 | 152 | 9 | 1 min |
| 3 | [ATS Strategy 2 Enhanced Optimized][Strategy2EnhancedOptimized-ES] *(one setting)* | **passed** | **1.40** | 0.90 | 1.91 | 0.84 | 0.31 | $1,962 | $15,325 | $3,359 | 0.58 | 1.37 | 79% | $38.90 | 394 | 50 | 2 | 52 | 1 | 75 min |
| 4 | [OrderFlox VBreak2 Optimized][OpenVBreak2Optimized-ES] *(one setting)* | **passed** | **1.37** | 1.28 | 1.45 | 1.19 | 0.70 | $14,535 | $113,510 | $12,815 | 1.13 | 1.32 | 58% | $105.79 | 1,073 | 137 | 6 | 168 | 9 | 1 min |
| 5 | [OrderFlox MORB V1 Overnight Optimized][OpenMORBV1OvernightOptimized-ES] *(one setting)* | **passed** | **1.17** | 1.02 | 1.33 | 0.57 | 0.76 | $10,288 | $80,346 | $13,514 | 0.76 | 1.32 | 41% | $116.61 | 689 | 88 | 12 | 178 | 1 | 2 min |
| 6 | [OrderFlox VBreak1][OpenVBreak1-ES] | **passed** | **1.16** | 1.08 | 1.24 | 0.83 | 0.72 | $11,447 | $89,399 | $10,687 | 1.07 | 1.30 | 42% | $88.78 | 1,007 | 129 | 10 | 135 | 9 | 1 min |
| 7 | [OrderFlox VBreak1 Optimized][OpenVBreak1Optimized-ES] **(basket)** *(one setting)* | **passed** | **1.16** | 1.09 | 1.22 | 1.06 | 0.72 | $11,708 | $91,435 | $11,203 | 1.05 | 1.32 | 39% | $86.59 | 1,056 | 135 | 10 | 126 | 9 | 1 min |
| 8 | [ATS Strategy 112 Optimized][Strategy112Optimized-ES] *(one setting)* | **passed**, size limit 0 | **1.15** | 0.69 | 1.62 | 0.55 | -0.09 | $3,860 | $30,145 | $14,978 | 0.26 | 1.20 | 19% | $33.20 | 908 | 116 | 27 | 66 | 0 | 8 min |
| 9 | [OrderFlox MORB V2 Overnight Optimized][OpenMORBV2OvernightOptimized-ES] *(one setting)* | **passed** | **0.96** | 0.71 | 1.22 | 0.28 | 0.28 | $10,235 | $79,932 | $24,325 | 0.42 | 1.17 | 50% | $68.85 | 1,161 | 149 | 8 | 221 | 2 | 1 min |
| 10 | [ATS Strategy 115 Optimized][Strategy115Optimized-ES] *(one setting)* | **passed** | **0.93** | 0.57 | 1.28 | 0.46 | -0.08 | $11,111 | $86,773 | $39,606 | 0.28 | 1.09 | 47% | $31.60 | 2,746 | 352 | 10 | 129 | 11 | 60 min |
| 11 | [NinjaBot Impulse Optimized][OpenImpulseOptimized-ES] *(one setting)* | **passed** | **0.81** | 0.63 | 0.99 | 0.67 |  | $12,412 | $96,930 | $42,629 | 0.29 | 1.15 | 42% | $87.48 | 1,108 | 142 | 12 | 376 | 1 | 5 min |
| 12 | [ATS Strategy 5 Enhanced Optimized][Strategy5EnhancedOptimized-ES] *(one setting)* | **passed** | **0.80** | 0.61 | 0.99 | 0.70 |  | $7,988 | $62,382 | $16,648 | 0.48 | 1.21 | 26% | $54.29 | 1,149 | 147 | 23 | 187 | 1 | 22 min |
| 13 | [ATS Strategy 120a Optimized][Strategy120aOptimized-ES] *(one setting)* | **passed**, size limit 0 | **0.80** | 0.53 | 1.07 | 0.19 |  | $14,733 | $115,058 | $52,305 | 0.28 | 1.08 | 55% | $48.86 | 2,355 | 302 | 8 | 465 | 0 | 60 min |
| 14 | [NinjaBot Volatility Optimized][OpenVolatilityOptimized-ES] *(one setting)* | **passed** | **0.75** | 0.18 | 1.32 | 0.22 |  | $3,168 | $24,739 | $67,645 | 0.05 | 1.03 | 42% | $9.04 | 2,738 | 351 | 12 | 88 | 10 | 5 min |
| 15 | [OrderFlox VORB][OpenVORB-ES] *(one setting)* | **passed** | **0.73** | 0.76 | 0.70 | 0.95 |  | $14,421 | $112,620 | $21,723 | 0.66 | 1.14 | 40% | $64.28 | 1,752 | 224 | 10 | 191 | 9 | 1 min |
| 16 | [OrderFlox PressureFlow][OpenPressureFlow-ES] | **passed** | **0.69** | 0.64 | 0.74 | 1.59 | 0.92 | $9,099 | $71,058 | $20,471 | 0.44 | 1.18 | 51% | $85.10 | 835 | 107 | 9 | 265 | 1 | 1 min |
| 17 | [ATS Strategy 1 Enhanced Optimized][Strategy1EnhancedOptimized-ES] *(one setting)* | **passed** | **0.55** | 0.23 | 0.87 | 0.38 |  | $2,509 | $19,594 | $20,193 | 0.12 | 1.05 | 34% | $16.56 | 1,183 | 151 | 16 | 210 | 1 | 28 min |
| 18 | [ATS Strategy 130 Optimized][Strategy130Optimized-ES] *(one setting)* | **passed** | **0.46** | 0.08 | 0.84 | 0.08 |  | $151 | $1,179 | $6,642 | 0.02 | 1.04 | 46% | $5.72 | 206 | 26 | 6 | 48 | 3 | 7 min |
| 19 | [ATS Strategy 120b Optimized][Strategy120bOptimized-ES] *(one setting)* *(standard fills)* | **passed**, size limit 0 | **0.41** | 0.17 | 0.66 | 0.06 |  | $2,759 | $21,546 | $39,491 | 0.07 | 1.04 | 54% | $17.13 | 1,258 | 161 | 11 | 277 | 0 | 80 min |
| 20 | [ATS Strategy 3 Enhanced (July) Optimized][Strategy3EnhJulyOptimized-ES] *(one setting)* | **passed** | **0.41** | 0.26 | 0.55 | 0.15 |  | $7,150 | $55,841 | $59,926 | 0.12 | 1.04 | 44% | $21.17 | 2,638 | 338 | 19 | 286 | 1 | 47 min |
| 21 | [ATS Strategy 134 Optimized][Strategy134Optimized-ES] *(one setting)* | **passed** | **0.22** | 0.18 | 0.27 | 0.52 |  | $1,475 | $11,520 | $14,711 | 0.10 | 1.05 | 42% | $15.02 | 767 | 98 | 9 | 61 | 16 | 21 min |
| 22 | [NinjaBot Momentum][OpenMomentum-ES] *(one setting)* | **passed** | **0.15** | 0.03 | 0.27 | 0.17 |  | $204 | $1,593 | $13,813 | 0.01 | 1.01 | 47% | $1.57 | 1,013 | 130 | 9 | 45 | 3 | 15 min |
| 23 | NinjaBot TS4 Optimized *(one setting)* | failed the test over time | **0.97** | 0.64 | 1.30 | -0.15 |  | $5,986 | $46,749 | $24,150 | 0.25 | 1.12 | 78% | $26.12 | 1,790 | 229 | 5 | 66 | 2 | 1 min |
| 24 | NinjaBot Momentum Optimized *(one setting)* | failed the test over time | **0.82** | 0.32 | 1.32 | -0.21 |  | $1,537 | $12,003 | $14,228 | 0.11 | 1.11 | 50% | $21.86 | 549 | 70 | 8 | 26 | 4 | 15 min |
| 25 | OrderFlox VBreak2 | failed the test over time | **0.52** | 0.22 | 0.82 | -0.70 | 0.01 | $1,896 | $14,804 | $28,677 | 0.07 | 1.03 | 64% | $6.82 | 2,171 | 278 | 8 | 73 | 9 | 1 min |
| 26 | ATS Strategy 120c Optimized *(one setting)* *(standard fills)* | loses money | **0.42** | -0.07 | 0.91 | -0.50 |  | -$1,733 | -$13,533 | $135,038 | -0.01 | 0.99 | 49% | -$5.74 | 2,358 | 302 | 16 | 272 | 0 | 100 min |
| 27 | ATS Strategy 185 (published rules) | failed the test over time | **0.34** | 0.21 | 0.47 | -0.37 |  | $3,289 | $25,685 | $23,411 | 0.14 | 1.13 | 45% | $71.75 | 358 | 46 | 9 | 555 | 0 | 60 min |
| 28 | ATS Strategy 4 Enhanced Optimized *(one setting)* | loses money | **0.33** | -0.17 | 0.82 | -0.42 |  | -$2,340 | -$18,278 | $68,763 | -0.03 | 0.93 | 45% | -$51.05 | 358 | 46 | 10 | 570 | 1 | 55 min |
| 29 | ATS Strategy 210B Optimized *(one setting)* | loses money | **0.32** | -0.05 | 0.70 | 0.05 |  | -$1,296 | -$10,121 | $84,143 | -0.02 | 0.99 | 41% | -$4.15 | 2,436 | 312 | 12 | 217 | 1 | 60 min |
| 30 | NinjaBot TS4 Optimized Hold-Limited *(one setting)* | failed the test over time | **0.22** | 0.10 | 0.35 | -0.53 |  | $680 | $5,308 | $25,517 | 0.03 | 1.03 | 91% | $2.92 | 1,820 | 233 | 3 | 35 | 3 | 1 min |
| 31 | NinjaBot Trend Optimized *(one setting)* | loses money | **0.21** | -0.14 | 0.57 | -0.26 |  | -$1,583 | -$12,361 | $43,042 | -0.04 | 0.97 | 47% | -$9.41 | 1,313 | 168 | 10 | 58 | 4 | 15 min |
| 32 | ATS Strategy 120a Enhanced Optimized *(one setting)* | failed the test over time | **0.19** | 0.10 | 0.28 | -0.15 |  | $2,492 | $19,460 | $36,331 | 0.07 | 1.02 | 56% | $9.91 | 1,963 | 251 | 6 | 300 | 1 | 60 min |
| 33 | ATS Strategy 223 (published rules) | loses money | **0.18** | -0.05 | 0.41 | 0.32 |  | -$246 | -$1,924 | $15,342 | -0.02 | 0.98 | 47% | -$4.95 | 389 | 50 | 8 | 69 | 2 | 1 min |
| 34 | ATS Strategy 210A Optimized *(one setting)* | loses money | **0.10** | -0.15 | 0.35 | -0.41 |  | -$2,850 | -$22,260 | $57,307 | -0.05 | 0.97 | 44% | -$11.97 | 1,860 | 238 | 12 | 169 | 1 | 60 min |
| 35 | NinjaBot Range Optimized | loses money | **-0.07** | -0.41 | 0.28 |  |  | -$8,222 | -$64,209 | $91,665 | -0.09 | 0.96 | 56% | -$10.37 | 6,191 | 793 | 9 | 118 | 0 | 5 min |
| 36 | OrderFlox MORB V2 Optimized | loses money | **-0.08** | -0.58 | 0.42 |  |  | -$9,086 | -$70,958 | $115,053 | -0.08 | 0.93 | 26% | -$20.17 | 3,518 | 450 | 28 | 155 | 0 | 1 min |
| 37 | ATS Strategy 101v2 Optimized | loses money | **-0.09** | -0.06 | -0.12 |  |  | -$217 | -$1,693 | $10,122 | -0.02 | 0.98 | 29% | -$3.13 | 541 | 69 | 14 | 59 | 3 | 90 min |
| 38 | NinjaBot Trend | loses money | **-0.11** | -0.53 | 0.31 |  | -0.90 | -$3,677 | -$28,715 | $41,353 | -0.09 | 0.91 | 45% | -$20.93 | 1,372 | 176 | 10 | 52 | 9 | 15 min |
| 39 | ATS Strategy 287 (published rules) | loses money | **-0.12** | -0.16 | -0.09 |  |  | -$3,827 | -$29,887 | $81,708 | -0.05 | 0.96 | 43% | -$16.79 | 1,780 | 228 | 10 | 390 | 0 | 60 min |
| 40 | OrderFlox MORB V1 | loses money | **-0.13** | -0.45 | 0.18 |  | -0.66 | -$3,766 | -$29,407 | $57,033 | -0.07 | 0.93 | 26% | -$14.97 | 1,964 | 251 | 23 | 110 | 0 | 1 min |
| 41 | ATS Strategy 159 Optimized | loses money | **-0.15** | -0.30 | -0.01 |  |  | -$3,106 | -$24,256 | $51,738 | -0.06 | 0.92 | 46% | -$17.80 | 1,363 | 175 | 13 | 55 | 10 | 8 min |
| 42 | NinjaBot Volatility | loses money | **-0.16** | -0.64 | 0.32 |  | -0.87 | -$5,768 | -$45,042 | $65,005 | -0.09 | 0.90 | 66% | -$23.64 | 1,905 | 244 | 7 | 21 | 22 | 5 min |
| 43 | OrderFlox MORB V2 | loses money | **-0.17** | -0.41 | 0.08 |  | -0.42 | -$4,142 | -$32,345 | $61,400 | -0.07 | 0.93 | 26% | -$16.47 | 1,964 | 251 | 21 | 136 | 0 | 1 min |
| 44 | ATS Strategy 4455 Optimized | loses money | **-0.23** | -0.21 | -0.25 |  |  | -$1,023 | -$7,987 | $15,079 | -0.07 | 0.83 | 65% | -$28.32 | 282 | 36 | 6 | 315 | 0 | 22 min |
| 45 | ATS Strategy 184 (published rules) | loses money | **-0.31** | -0.18 | -0.44 |  |  | -$2,033 | -$15,875 | $39,735 | -0.05 | 0.94 | 49% | -$26.11 | 608 | 78 | 13 | 226 | 0 | 60 min |
| 46 | ATS Strategy 131 Optimized | loses money | **-0.43** | -0.48 | -0.37 |  |  | -$2,948 | -$23,024 | $29,406 | -0.10 | 0.92 | 44% | -$13.76 | 1,673 | 214 | 11 | 27 | 0 | 16 min |
| 47 | OrderFlox MORB V1 Optimized | loses money | **-0.58** | -1.00 | -0.16 |  |  | -$10,721 | -$83,726 | $101,534 | -0.11 | 0.89 | 37% | -$22.95 | 3,648 | 467 | 18 | 81 | 0 | 1 min |
| 48 | ATS Strategy 182 (published rules) | loses money | **-0.69** | -0.62 | -0.76 |  |  | -$7,942 | -$62,019 | $63,250 | -0.13 | 0.84 | 47% | -$51.26 | 1,210 | 155 | 10 | 156 | 0 | 60 min |
| 49 | NinjaBot Range | loses money | **-0.70** | -1.10 | -0.31 |  |  | -$8,614 | -$67,269 | $71,753 | -0.12 | 0.86 | 49% | -$23.90 | 2,815 | 360 | 10 | 69 | 0 | 5 min |
| 50 | NinjaBot TS4 *(one setting)* | loses money | **-0.81** | -0.87 | -0.76 | -1.48 |  | -$4,118 | -$32,161 | $35,794 | -0.12 | 0.88 | 80% | -$10.83 | 2,969 | 380 | 4 | 18 | 3 | 1 min |
| 51 | NinjaBot Volatility Optimized Hold-Limited | loses money | **-1.02** | -1.21 | -0.84 |  |  | -$19,284 | -$150,595 | $173,123 | -0.11 | 0.88 | 75% | -$23.10 | 6,519 | 835 | 7 | 23 | 12 | 5 min |
| 52 | ATS Strategy 3 Enhanced Optimized | loses money | **-1.43** | -1.58 | -1.28 |  |  | -$11,191 | -$87,397 | $91,087 | -0.12 | 0.86 | 43% | -$26.07 | 3,353 | 429 | 12 | 72 | 1 | 135 min |
| 53 | NinjaBot Impulse | loses money | **-1.61** | -1.46 | -1.75 |  |  | -$6,369 | -$49,735 | $51,580 | -0.12 | 0.79 | 79% | -$21.90 | 2,271 | 291 | 4 | 32 | 1 | 5 min |
| 54 | ATS Strategy 292 (published rules) | loses money | **-4.44** | -5.28 | -3.60 |  |  | -$41,913 | -$327,324 | $328,050 | -0.13 | 0.66 | 27% | -$29.49 | 11,099 | 1,421 | 39 | 6 | 1 | 1 min |
| 55 | ATS Strategy 133 Optimized *(one setting)* | loses money | **-6.01** | -5.70 | -6.32 | -5.45 | 1.95 | -$4,597 | -$35,902 | $35,902 | -0.13 | 0.32 | 9% | -$34.16 | 1,051 | 135 | 47 | 2 | 10 | 124 min |

## MES

Micro E-mini S&P 500. Capital for one contract: $8,388 (three times the initial margin of 8 December). 55 strategies ranked, 15 passed.

| # | Strategy | Result | Score | Sharpe, all years | Sharpe since 2024 | Test over time, 2021 to 2024 | January choice, 2021 to 2026 | Net a year | Net, all years | Largest drawdown | Calmar | Profit factor | Winners | Average trade | Trades | Trades a year | Longest losing streak | Minutes held, average | Size limit, one order | Bars |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | [OrderFlox PressureFlow Optimized][OpenPressureFlowOptimized-MES] **(basket)** *(one setting)* | **passed** | **1.33** | 0.92 | 1.75 | 1.13 | 0.27 | $792 | $6,155 | $1,682 | 0.47 | 1.32 | 45% | $10.04 | 613 | 79 | 9 | 126 | 7 | 1 min |
| 2 | [OrderFlox VBreak2 Optimized][OpenVBreak2Optimized-MES] *(one setting)* | **passed** | **1.18** | 1.03 | 1.34 | 1.01 | 0.31 | $1,219 | $9,472 | $1,950 | 0.63 | 1.25 | 58% | $8.75 | 1,082 | 139 | 7 | 179 | 7 | 1 min |
| 3 | [OrderFlox VBreak1 Optimized][OpenVBreak1Optimized-MES] *(one setting)* | **passed** | **1.13** | 1.10 | 1.16 | 1.06 | 0.55 | $899 | $6,986 | $864 | 1.04 | 1.49 | 50% | $13.72 | 509 | 66 | 9 | 163 | 8 | 1 min |
| 4 | [OrderFlox VORB Optimized][OpenVORBOptimized-MES] *(one setting)* | **passed** | **1.11** | 0.82 | 1.41 | 0.60 | 0.82 | $1,339 | $10,406 | $2,200 | 0.61 | 1.16 | 34% | $6.00 | 1,735 | 223 | 17 | 151 | 7 | 1 min |
| 5 | [OrderFlox MORB V1 Overnight Optimized][OpenMORBV1OvernightOptimized-MES] *(one setting)* | **passed** | **1.07** | 1.03 | 1.12 | 0.35 | 0.57 | $1,088 | $8,455 | $1,151 | 0.95 | 1.32 | 45% | $12.45 | 679 | 87 | 11 | 197 | 2 | 2 min |
| 6 | [NinjaBot Impulse Optimized][OpenImpulseOptimized-MES] *(one setting)* | **passed** | **0.92** | 0.84 | 1.01 | 0.79 | 0.52 | $1,649 | $12,814 | $2,660 | 0.62 | 1.21 | 42% | $12.17 | 1,053 | 136 | 10 | 371 | 1 | 5 min |
| 7 | [OrderFlox VBreak1][OpenVBreak1-MES] | **passed** | **0.88** | 0.80 | 0.97 | 0.25 | 0.87 | $725 | $5,632 | $1,310 | 0.55 | 1.24 | 47% | $6.90 | 816 | 105 | 11 | 146 | 7 | 1 min |
| 8 | [OrderFlox MORB V2 Overnight Optimized][OpenMORBV2OvernightOptimized-MES] *(one setting)* | **passed** | **0.83** | 0.55 | 1.11 | 0.06 | 0.38 | $804 | $6,245 | $2,608 | 0.31 | 1.13 | 50% | $5.42 | 1,153 | 148 | 8 | 234 | 3 | 1 min |
| 9 | [OrderFlox PressureFlow][OpenPressureFlow-MES] | **passed** | **0.76** | 0.65 | 0.86 | 1.23 | 0.72 | $926 | $7,195 | $2,155 | 0.43 | 1.18 | 52% | $8.62 | 835 | 107 | 11 | 259 | 1 | 1 min |
| 10 | [OrderFlox VORB][OpenVORB-MES] *(one setting)* | **passed** | **0.74** | 0.81 | 0.67 | 0.89 |  | $1,532 | $11,907 | $2,467 | 0.62 | 1.15 | 41% | $6.88 | 1,731 | 223 | 10 | 192 | 7 | 1 min |
| 11 | [ATS Strategy 120a Optimized][Strategy120aOptimized-MES] *(one setting)* | **passed**, size limit 0 | **0.65** | 0.41 | 0.90 | 0.03 | 0.38 | $1,137 | $8,835 | $5,604 | 0.20 | 1.06 | 54% | $3.77 | 2,345 | 302 | 9 | 467 | 0 | 60 min |
| 12 | [ATS Strategy 115 Optimized][Strategy115Optimized-MES] *(one setting)* | **passed** | **0.59** | 0.29 | 0.88 | 0.32 |  | $584 | $4,536 | $4,086 | 0.14 | 1.05 | 46% | $1.66 | 2,727 | 351 | 10 | 129 | 9 | 60 min |
| 13 | [ATS Strategy 5 Enhanced Optimized][Strategy5EnhancedOptimized-MES] *(one setting)* | **passed** | **0.52** | 0.33 | 0.70 | 0.41 |  | $424 | $3,291 | $2,058 | 0.21 | 1.11 | 25% | $2.88 | 1,142 | 147 | 22 | 185 | 1 | 22 min |
| 14 | [ATS Strategy 3 Enhanced (July) Optimized][Strategy3EnhJulyOptimized-MES] *(one setting)* | **passed** | **0.27** | 0.10 | 0.44 | 0.01 |  | $268 | $2,079 | $6,683 | 0.04 | 1.02 | 43% | $0.79 | 2,631 | 339 | 19 | 285 | 1 | 47 min |
| 15 | [ATS Strategy 2 Enhanced Optimized][Strategy2EnhancedOptimized-MES] *(one setting)* | **passed** | **0.19** | 0.03 | 0.34 | 0.32 |  | $8 | $59 | $471 | 0.02 | 1.01 | 77% | $0.15 | 398 | 51 | 3 | 56 | 1 | 75 min |
| 16 | NinjaBot TS4 Optimized *(one setting)* | failed the test over time | **0.71** | 0.29 | 1.13 | -0.36 |  | $268 | $2,083 | $2,809 | 0.10 | 1.05 | 78% | $1.17 | 1,773 | 228 | 5 | 67 | 1 | 1 min |
| 17 | NinjaBot Momentum Optimized *(one setting)* | loses money | **0.47** | 0.00 | 0.94 | -0.63 |  | -$2 | -$17 | $2,123 | 0.00 | 1.00 | 48% | -$0.03 | 547 | 70 | 8 | 26 | 4 | 15 min |
| 18 | NinjaBot Volatility Optimized *(one setting)* | loses money | **0.42** | -0.24 | 1.09 | -0.37 |  | -$424 | -$3,295 | $11,348 | -0.04 | 0.96 | 41% | -$1.21 | 2,719 | 350 | 11 | 88 | 6 | 5 min |
| 19 | ATS Strategy 112 Optimized *(one setting)* | failed the test over time | **0.35** | 0.08 | 0.62 | -0.04 |  | $30 | $233 | $1,314 | 0.02 | 1.03 | 19% | $0.52 | 450 | 58 | 18 | 64 | 1 | 8 min |
| 20 | ATS Strategy 185 (published rules) | failed the test over time | **0.29** | 0.17 | 0.42 | -0.44 |  | $267 | $2,074 | $2,502 | 0.11 | 1.10 | 45% | $5.79 | 358 | 46 | 9 | 555 | 1 | 60 min |
| 21 | ATS Strategy 4 Enhanced Optimized *(one setting)* | loses money | **0.29** | -0.22 | 0.80 | -0.57 |  | -$300 | -$2,327 | $6,964 | -0.04 | 0.91 | 45% | -$6.38 | 365 | 47 | 9 | 562 | 1 | 55 min |
| 22 | ATS Strategy 120c Optimized *(one setting)* *(standard fills)* | loses money | **0.29** | -0.20 | 0.77 | -0.62 |  | -$497 | -$3,862 | $14,883 | -0.03 | 0.97 | 49% | -$1.65 | 2,347 | 302 | 16 | 272 | 0 | 100 min |
| 23 | ATS Strategy 120b Optimized *(one setting)* *(standard fills)* | failed the test over time | **0.28** | 0.05 | 0.51 | -0.09 |  | $88 | $687 | $4,275 | 0.02 | 1.01 | 53% | $0.55 | 1,252 | 161 | 9 | 277 | 0 | 80 min |
| 24 | ATS Strategy 1 Enhanced Optimized *(one setting)* | loses money | **0.23** | -0.04 | 0.49 | 0.31 |  | -$44 | -$343 | $2,609 | -0.02 | 0.99 | 33% | -$0.30 | 1,141 | 147 | 14 | 209 | 1 | 28 min |
| 25 | ATS Strategy 130 Optimized *(one setting)* | loses money | **0.12** | -0.27 | 0.50 | -0.46 |  | -$50 | -$392 | $939 | -0.05 | 0.89 | 46% | -$1.89 | 208 | 27 | 8 | 47 | 2 | 7 min |
| 26 | ATS Strategy 120a Enhanced Optimized *(one setting)* | loses money | **0.09** | -0.03 | 0.20 | -0.34 |  | -$71 | -$551 | $4,881 | -0.01 | 1.00 | 55% | -$0.28 | 1,954 | 251 | 7 | 302 | 1 | 60 min |
| 27 | ATS Strategy 210B Optimized *(one setting)* | loses money | **0.07** | -0.34 | 0.48 | -0.19 |  | -$819 | -$6,361 | $11,734 | -0.07 | 0.94 | 41% | -$2.65 | 2,397 | 309 | 15 | 217 | 1 | 60 min |
| 28 | ATS Strategy 223 (published rules) | loses money | **0.05** | -0.19 | 0.30 | 0.27 |  | -$98 | -$762 | $1,732 | -0.06 | 0.91 | 46% | -$1.97 | 386 | 50 | 8 | 69 | 1 | 1 min |
| 29 | NinjaBot Trend Optimized *(one setting)* | loses money | **0.02** | -0.28 | 0.31 | -0.28 |  | -$301 | -$2,341 | $4,267 | -0.07 | 0.94 | 46% | -$1.83 | 1,282 | 165 | 10 | 58 | 4 | 15 min |
| 30 | ATS Strategy 134 Optimized | loses money | **-0.02** | -0.07 | 0.02 |  |  | -$55 | -$426 | $1,857 | -0.03 | 0.98 | 42% | -$0.57 | 754 | 97 | 9 | 61 | 12 | 21 min |
| 31 | ATS Strategy 210A Optimized | loses money | **-0.03** | -0.33 | 0.28 |  |  | -$624 | -$4,845 | $8,387 | -0.07 | 0.93 | 43% | -$2.68 | 1,805 | 232 | 12 | 169 | 1 | 60 min |
| 32 | OrderFlox VBreak2 | loses money | **-0.03** | -0.24 | 0.19 |  | -0.80 | -$212 | -$1,650 | $3,151 | -0.07 | 0.97 | 64% | -$0.76 | 2,185 | 281 | 8 | 72 | 7 | 1 min |
| 33 | NinjaBot Momentum | loses money | **-0.14** | -0.28 | 0.00 |  |  | -$185 | -$1,439 | $1,789 | -0.10 | 0.94 | 46% | -$1.45 | 993 | 128 | 9 | 45 | 3 | 15 min |
| 34 | ATS Strategy 4455 Optimized | loses money | **-0.22** | -0.29 | -0.15 |  |  | -$152 | -$1,183 | $1,720 | -0.09 | 0.77 | 68% | -$4.16 | 284 | 37 | 6 | 308 | 0 | 22 min |
| 35 | NinjaBot Trend | loses money | **-0.24** | -0.65 | 0.16 |  | -0.85 | -$450 | -$3,493 | $4,812 | -0.09 | 0.89 | 45% | -$2.57 | 1,358 | 175 | 11 | 52 | 7 | 15 min |
| 36 | NinjaBot TS4 Optimized Hold-Limited | loses money | **-0.27** | -0.48 | -0.05 |  |  | -$329 | -$2,558 | $3,355 | -0.10 | 0.87 | 90% | -$1.42 | 1,800 | 232 | 4 | 35 | 2 | 1 min |
| 37 | ATS Strategy 287 (published rules) | loses money | **-0.32** | -0.31 | -0.33 |  |  | -$747 | -$5,805 | $9,765 | -0.08 | 0.93 | 42% | -$3.24 | 1,791 | 231 | 11 | 388 | 1 | 60 min |
| 38 | ATS Strategy 184 (published rules) | loses money | **-0.42** | -0.27 | -0.57 |  |  | -$311 | -$2,416 | $4,374 | -0.07 | 0.90 | 48% | -$3.97 | 608 | 78 | 15 | 226 | 1 | 60 min |
| 39 | ATS Strategy 101v2 Optimized | loses money | **-0.45** | -0.49 | -0.41 |  |  | -$174 | -$1,355 | $1,611 | -0.11 | 0.88 | 29% | -$2.49 | 545 | 70 | 14 | 60 | 2 | 90 min |
| 40 | NinjaBot Range Optimized | loses money | **-0.49** | -0.93 | -0.05 |  |  | -$1,878 | -$14,595 | $15,362 | -0.12 | 0.92 | 55% | -$2.37 | 6,147 | 791 | 12 | 119 | 0 | 5 min |
| 41 | OrderFlox MORB V2 | loses money | **-0.52** | -0.73 | -0.30 |  | -0.98 | -$676 | -$5,252 | $7,259 | -0.09 | 0.88 | 33% | -$2.69 | 1,954 | 251 | 15 | 115 | 0 | 1 min |
| 42 | OrderFlox MORB V2 Optimized | loses money | **-0.59** | -0.97 | -0.20 |  |  | -$1,519 | -$11,804 | $14,907 | -0.10 | 0.88 | 26% | -$3.38 | 3,491 | 449 | 36 | 156 | 0 | 1 min |
| 43 | OrderFlox MORB V1 | loses money | **-0.63** | -0.94 | -0.31 |  | -1.27 | -$797 | -$6,194 | $8,028 | -0.10 | 0.85 | 26% | -$3.17 | 1,954 | 251 | 27 | 111 | 0 | 1 min |
| 44 | ATS Strategy 159 Optimized | loses money | **-0.63** | -0.72 | -0.54 |  |  | -$772 | -$5,996 | $7,105 | -0.11 | 0.81 | 44% | -$4.42 | 1,357 | 175 | 16 | 57 | 7 | 8 min |
| 45 | NinjaBot Volatility | loses money | **-0.68** | -1.08 | -0.29 |  | -1.10 | -$1,074 | -$8,345 | $9,851 | -0.11 | 0.84 | 58% | -$4.47 | 1,865 | 240 | 9 | 26 | 20 | 5 min |
| 46 | ATS Strategy 131 Optimized | loses money | **-0.73** | -0.80 | -0.67 |  |  | -$476 | -$3,701 | $3,878 | -0.12 | 0.87 | 43% | -$2.17 | 1,702 | 219 | 14 | 28 | 0 | 16 min |
| 47 | OrderFlox MORB V1 Optimized | loses money | **-0.85** | -1.44 | -0.25 |  |  | -$1,630 | -$12,663 | $13,917 | -0.12 | 0.83 | 37% | -$3.49 | 3,627 | 467 | 18 | 82 | 0 | 1 min |
| 48 | ATS Strategy 182 (published rules) | loses money | **-0.88** | -0.79 | -0.98 |  |  | -$1,012 | -$7,864 | $7,974 | -0.13 | 0.80 | 46% | -$6.50 | 1,210 | 156 | 10 | 156 | 1 | 60 min |
| 49 | NinjaBot Range | loses money | **-1.23** | -1.50 | -0.96 |  |  | -$1,181 | -$9,178 | $9,620 | -0.12 | 0.81 | 48% | -$3.29 | 2,786 | 359 | 13 | 69 | 0 | 5 min |
| 50 | NinjaBot Volatility Optimized Hold-Limited | loses money | **-1.72** | -2.03 | -1.41 |  |  | -$3,224 | -$25,051 | $26,509 | -0.12 | 0.81 | 74% | -$3.93 | 6,377 | 821 | 9 | 23 | 10 | 5 min |
| 51 | NinjaBot TS4 *(one setting)* | loses money | **-2.05** | -2.11 | -1.99 | -2.53 |  | -$953 | -$7,404 | $7,468 | -0.13 | 0.73 | 80% | -$2.49 | 2,968 | 382 | 4 | 18 | 2 | 1 min |
| 52 | NinjaBot Impulse | loses money | **-2.21** | -2.09 | -2.34 |  |  | -$911 | -$7,080 | $7,143 | -0.13 | 0.71 | 80% | -$3.11 | 2,276 | 293 | 4 | 31 | 1 | 5 min |
| 53 | ATS Strategy 3 Enhanced Optimized | loses money | **-2.78** | -2.74 | -2.81 |  |  | -$2,463 | -$19,135 | $19,135 | -0.13 | 0.81 | 43% | -$3.71 | 5,159 | 664 | 14 | 63 | 1 | 135 min |
| 54 | ATS Strategy 292 (published rules) | loses money | **-6.42** | -7.55 | -5.28 |  |  | -$5,937 | -$46,126 | $46,126 | -0.13 | 0.56 | 25% | -$4.19 | 11,013 | 1,417 | 43 | 6 | 1 | 1 min |
| 55 | ATS Strategy 133 Optimized | loses money | **-8.67** | -8.34 | -8.99 |  |  | -$744 | -$5,779 | $5,779 | -0.13 | 0.23 | 9% | -$4.80 | 1,203 | 155 | 50 | 2 | 7 | 124 min |

## TN

Ultra 10-Year T-Note. Capital for one contract: $8,415 (three times the initial margin of 8 December). 54 strategies ranked, none passed.

| # | Strategy | Result | Score | Sharpe, all years | Sharpe since 2024 | Test over time, 2021 to 2024 | Net a year | Net, all years | Largest drawdown | Calmar | Profit factor | Winners | Average trade | Trades | Trades a year | Longest losing streak | Minutes held, average | Size limit, one order | Bars |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | [OrderFlox PressureFlow][OpenPressureFlow-TN] | failed the test over time | **0.11** | 0.16 | 0.06 | -0.93 | $232 | $1,799 | $4,165 | 0.06 | 1.09 | 47% | $9.78 | 184 | 24 | 6 | 208 | 0 | 1 min |
| 2 | ATS Strategy 4 Enhanced Optimized | failed the test over time | **0.06** | 0.36 | -0.24 | -0.08 | $1,142 | $8,872 | $6,153 | 0.19 | 1.16 | 45% | $28.53 | 311 | 40 | 9 | 626 | 0 | 55 min |
| 3 | ATS Strategy 134 Optimized | loses money | **-0.11** | -0.28 | 0.06 | -1.52 | -$533 | -$4,140 | $6,807 | -0.08 | 0.89 | 42% | -$11.34 | 365 | 47 | 10 | 257 | 1 | 21 min |
| 4 | ATS Strategy 4455 Optimized | loses money | **-0.12** | -0.53 | 0.29 |  | -$412 | -$3,199 | $4,159 | -0.10 | 0.49 | 95% | -$15.16 | 211 | 27 | 1 | 219 | 0 | 22 min |
| 5 | ATS Strategy 223 (published rules) | loses money | **-0.39** | -0.74 | -0.04 |  | -$1,404 | -$10,908 | $15,056 | -0.09 | 0.72 | 40% | -$28.04 | 389 | 50 | 8 | 150 | 1 | 1 min |
| 6 | ATS Strategy 101v2 Optimized | loses money | **-0.41** | -0.10 | -0.71 |  | -$167 | -$1,295 | $3,732 | -0.04 | 0.94 | 52% | -$6.89 | 188 | 24 | 6 | 356 | 1 | 90 min |
| 7 | ATS Strategy 185 (published rules) | loses money | **-0.46** | -0.15 | -0.77 |  | -$218 | -$1,694 | $6,175 | -0.04 | 0.93 | 44% | -$6.70 | 253 | 33 | 14 | 555 | 0 | 60 min |
| 8 | OrderFlox PressureFlow Optimized | loses money | **-0.55** | -0.38 | -0.71 |  | -$416 | -$3,231 | $7,274 | -0.06 | 0.81 | 38% | -$19.70 | 164 | 21 | 14 | 131 | 1 | 1 min |
| 9 | OrderFlox VBreak1 | loses money | **-1.16** | -0.88 | -1.45 |  | -$2,353 | -$18,281 | $22,008 | -0.11 | 0.78 | 44% | -$26.61 | 687 | 88 | 10 | 194 | 1 | 1 min |
| 10 | OrderFlox VBreak1 Optimized | loses money | **-1.20** | -1.00 | -1.41 |  | -$2,276 | -$17,686 | $20,379 | -0.11 | 0.75 | 41% | -$28.90 | 612 | 79 | 11 | 151 | 1 | 1 min |
| 11 | ATS Strategy 115 Optimized | loses money | **-1.28** | -0.56 | -2.01 |  | -$3,409 | -$26,487 | $31,823 | -0.11 | 0.91 | 45% | -$12.02 | 2,203 | 284 | 13 | 364 | 1 | 60 min |
| 12 | ATS Strategy 2 Enhanced Optimized | loses money | **-1.42** | -1.67 | -1.18 |  | -$1,261 | -$9,799 | $9,855 | -0.13 | 0.55 | 48% | -$34.14 | 287 | 37 | 7 | 72 | 1 | 75 min |
| 13 | NinjaBot Impulse Optimized | loses money | **-1.43** | -1.21 | -1.64 |  | -$4,038 | -$31,373 | $31,435 | -0.13 | 0.74 | 38% | -$43.94 | 714 | 92 | 11 | 305 | 1 | 5 min |
| 14 | ATS Strategy 120b Optimized *(standard fills)* | loses money | **-1.52** | -1.50 | -1.54 |  | -$6,492 | -$50,444 | $53,854 | -0.12 | 0.72 | 43% | -$42.21 | 1,195 | 154 | 13 | 327 | 0 | 80 min |
| 15 | ATS Strategy 5 Enhanced Optimized | loses money | **-1.52** | -1.48 | -1.56 |  | -$5,553 | -$43,146 | $43,318 | -0.13 | 0.71 | 29% | -$38.11 | 1,132 | 146 | 15 | 250 | 0 | 22 min |
| 16 | NinjaBot Momentum Optimized | loses money | **-1.57** | -1.66 | -1.47 |  | -$3,404 | -$26,449 | $27,183 | -0.13 | 0.65 | 42% | -$33.23 | 796 | 102 | 11 | 48 | 3 | 15 min |
| 17 | ATS Strategy 120a Enhanced Optimized | loses money | **-1.61** | -1.58 | -1.64 |  | -$10,196 | -$79,218 | $79,841 | -0.13 | 0.77 | 46% | -$40.52 | 1,955 | 252 | 11 | 387 | 0 | 60 min |
| 18 | ATS Strategy 287 (published rules) | loses money | **-1.62** | -1.24 | -1.99 |  | -$5,550 | -$43,120 | $44,310 | -0.13 | 0.77 | 36% | -$22.20 | 1,942 | 250 | 14 | 363 | 0 | 60 min |
| 19 | ATS Strategy 120c Optimized *(standard fills)* | loses money | **-1.63** | -1.61 | -1.65 |  | -$9,900 | -$76,923 | $82,222 | -0.12 | 0.78 | 52% | -$32.76 | 2,348 | 302 | 10 | 274 | 0 | 100 min |
| 20 | ATS Strategy 120a Optimized | loses money | **-1.70** | -1.63 | -1.78 |  | -$11,740 | -$91,220 | $94,912 | -0.12 | 0.79 | 46% | -$38.92 | 2,344 | 302 | 11 | 523 | 0 | 60 min |
| 21 | ATS Strategy 3 Enhanced (July) Optimized | loses money | **-1.71** | -1.34 | -2.08 |  | -$9,625 | -$74,781 | $81,937 | -0.12 | 0.82 | 41% | -$27.73 | 2,697 | 347 | 15 | 346 | 1 | 47 min |
| 22 | OrderFlox VORB | loses money | **-1.72** | -1.26 | -2.19 |  | -$3,647 | -$28,338 | $30,468 | -0.12 | 0.72 | 35% | -$36.71 | 772 | 99 | 12 | 139 | 1 | 1 min |
| 23 | ATS Strategy 159 Optimized | loses money | **-1.79** | -1.36 | -2.22 |  | -$2,904 | -$22,564 | $22,801 | -0.13 | 0.59 | 24% | -$31.91 | 707 | 91 | 25 | 147 | 0 | 8 min |
| 24 | NinjaBot Trend Optimized | loses money | **-1.89** | -1.93 | -1.84 |  | -$4,265 | -$33,137 | $33,668 | -0.13 | 0.61 | 40% | -$36.74 | 902 | 116 | 14 | 50 | 3 | 15 min |
| 25 | ATS Strategy 1 Enhanced Optimized | loses money | **-1.90** | -1.42 | -2.37 |  | -$7,922 | -$61,549 | $65,918 | -0.12 | 0.79 | 37% | -$29.35 | 2,097 | 270 | 15 | 297 | 0 | 28 min |
| 26 | OrderFlox MORB V2 Overnight Optimized | loses money | **-1.91** | -1.38 | -2.45 |  | -$3,285 | -$25,522 | $28,764 | -0.11 | 0.72 | 35% | -$30.60 | 834 | 107 | 10 | 151 | 0 | 1 min |
| 27 | OrderFlox MORB V1 Overnight Optimized | loses money | **-2.00** | -1.81 | -2.20 |  | -$3,382 | -$26,274 | $26,696 | -0.13 | 0.61 | 25% | -$44.76 | 587 | 76 | 15 | 125 | 0 | 2 min |
| 28 | ATS Strategy 184 (published rules) | loses money | **-2.15** | -1.71 | -2.58 |  | -$3,936 | -$30,583 | $30,794 | -0.13 | 0.52 | 36% | -$47.42 | 645 | 83 | 12 | 227 | 0 | 60 min |
| 29 | OrderFlox VORB Optimized | loses money | **-2.35** | -1.69 | -3.01 |  | -$3,214 | -$24,975 | $27,690 | -0.12 | 0.63 | 25% | -$34.50 | 724 | 93 | 16 | 71 | 1 | 1 min |
| 30 | ATS Strategy 210B Optimized | loses money | **-2.40** | -1.58 | -3.22 |  | -$6,858 | -$53,288 | $53,288 | -0.13 | 0.74 | 39% | -$29.87 | 1,784 | 230 | 10 | 251 | 1 | 60 min |
| 31 | NinjaBot Volatility Optimized | loses money | **-2.56** | -1.88 | -3.23 |  | -$7,281 | -$56,569 | $57,990 | -0.13 | 0.73 | 34% | -$29.87 | 1,894 | 244 | 13 | 108 | 2 | 5 min |
| 32 | ATS Strategy 210A Optimized | loses money | **-2.70** | -1.91 | -3.49 |  | -$8,278 | -$64,322 | $64,322 | -0.13 | 0.72 | 38% | -$33.40 | 1,926 | 248 | 12 | 229 | 1 | 60 min |
| 33 | NinjaBot Volatility Optimized Hold-Limited | loses money | **-2.76** | -2.73 | -2.79 |  | -$8,554 | -$66,467 | $66,712 | -0.13 | 0.61 | 57% | -$34.42 | 1,931 | 249 | 7 | 31 | 3 | 5 min |
| 34 | NinjaBot Volatility | loses money | **-2.76** | -2.70 | -2.83 |  | -$8,053 | -$62,572 | $62,599 | -0.13 | 0.60 | 53% | -$34.30 | 1,824 | 235 | 8 | 28 | 4 | 5 min |
| 35 | ATS Strategy 182 (published rules) | loses money | **-2.90** | -2.37 | -3.42 |  | -$6,371 | -$49,503 | $50,787 | -0.13 | 0.54 | 34% | -$41.05 | 1,206 | 155 | 16 | 185 | 0 | 60 min |
| 36 | NinjaBot TS4 Optimized | loses money | **-2.90** | -2.13 | -3.67 |  | -$6,621 | -$51,440 | $51,440 | -0.13 | 0.71 | 68% | -$27.99 | 1,838 | 237 | 7 | 100 | 0 | 1 min |
| 37 | NinjaBot TS4 Optimized Hold-Limited | loses money | **-2.90** | -2.22 | -3.58 |  | -$6,677 | -$51,876 | $52,297 | -0.13 | 0.67 | 73% | -$27.07 | 1,916 | 247 | 5 | 99 | 0 | 1 min |
| 38 | ATS Strategy 130 Optimized | loses money | **-2.94** | -2.87 | -3.01 |  | -$959 | -$7,452 | $7,452 | -0.13 | 0.20 | 21% | -$38.02 | 196 | 25 | 21 | 15 | 1 | 7 min |
| 39 | NinjaBot Momentum | loses money | **-3.21** | -3.37 | -3.05 |  | -$4,280 | -$33,253 | $33,602 | -0.13 | 0.50 | 43% | -$35.56 | 935 | 120 | 11 | 21 | 3 | 15 min |
| 40 | ATS Strategy 112 Optimized | loses money | **-3.57** | -3.07 | -4.07 |  | -$1,217 | -$9,454 | $9,454 | -0.13 | 0.28 | 7% | -$28.65 | 330 | 42 | 67 | 9 | 0 | 8 min |
| 41 | OrderFlox VBreak2 Optimized | loses money | **-4.00** | -4.30 | -3.69 |  | -$4,662 | -$36,222 | $36,222 | -0.13 | 0.37 | 42% | -$34.27 | 1,057 | 136 | 11 | 26 | 1 | 1 min |
| 42 | NinjaBot Trend | loses money | **-5.06** | -5.21 | -4.91 |  | -$6,382 | -$49,585 | $49,635 | -0.13 | 0.40 | 30% | -$36.46 | 1,360 | 175 | 17 | 17 | 2 | 15 min |
| 43 | ATS Strategy 131 Optimized | loses money | **-5.08** | -4.90 | -5.27 |  | -$3,538 | -$27,493 | $27,493 | -0.13 | 0.22 | 22% | -$36.56 | 752 | 97 | 24 | 18 | 0 | 16 min |
| 44 | NinjaBot Range Optimized | loses money | **-5.15** | -4.79 | -5.52 |  | -$11,656 | -$90,564 | $90,911 | -0.13 | 0.52 | 58% | -$33.28 | 2,721 | 350 | 9 | 106 | 0 | 5 min |
| 45 | OrderFlox VBreak2 | loses money | **-5.27** | -5.81 | -4.74 |  | -$9,164 | -$71,206 | $71,277 | -0.13 | 0.42 | 58% | -$32.91 | 2,164 | 279 | 10 | 31 | 1 | 1 min |
| 46 | OrderFlox MORB V2 Optimized | loses money | **-6.93** | -5.97 | -7.90 |  | -$16,756 | -$130,192 | $130,196 | -0.13 | 0.46 | 14% | -$36.03 | 3,613 | 465 | 35 | 62 | 0 | 1 min |
| 47 | OrderFlox MORB V2 | loses money | **-8.62** | -7.50 | -9.75 |  | -$17,727 | -$137,735 | $137,895 | -0.13 | 0.37 | 12% | -$37.56 | 3,667 | 472 | 38 | 44 | 0 | 1 min |
| 48 | NinjaBot Impulse | loses money | **-9.62** | -9.54 | -9.70 |  | -$10,563 | -$82,072 | $82,072 | -0.13 | 0.03 | 8% | -$32.03 | 2,562 | 330 | 128 | 12 | 0 | 5 min |
| 49 | OrderFlox MORB V1 Optimized | loses money | **-11.36** | -9.39 | -13.33 |  | -$17,814 | -$138,410 | $138,410 | -0.13 | 0.30 | 9% | -$37.30 | 3,711 | 478 | 55 | 31 | 0 | 1 min |
| 50 | OrderFlox MORB V1 | loses money | **-11.53** | -9.52 | -13.54 |  | -$18,035 | -$140,126 | $140,126 | -0.13 | 0.29 | 9% | -$37.69 | 3,718 | 479 | 55 | 31 | 0 | 1 min |
| 51 | NinjaBot TS4 | loses money | **-12.26** | -12.53 | -11.99 |  | -$15,909 | -$123,609 | $123,625 | -0.13 | 0.07 | 21% | -$32.87 | 3,761 | 484 | 26 | 6 | 1 | 1 min |
| 52 | ATS Strategy 292 (published rules) | loses money | **-15.04** | -14.94 | -15.13 |  | -$25,961 | -$201,716 | $201,716 | -0.13 | 0.23 | 15% | -$36.52 | 5,523 | 711 | 45 | 5 | 1 | 1 min |
| 53 | ATS Strategy 133 Optimized | loses money | **-15.08** | -14.65 | -15.50 |  | -$5,824 | -$45,248 | $45,248 | -0.13 | 0.01 | 3% | -$37.80 | 1,197 | 154 | 105 | 2 | 1 | 124 min |
| 54 | ATS Strategy 3 Enhanced Optimized | loses money | **-15.39** | -14.80 | -15.97 |  | -$14,880 | -$115,619 | $116,027 | -0.13 | 0.35 | 32% | -$36.15 | 3,198 | 412 | 19 | 24 | 0 | 135 min |

Not ranked: NinjaBot Range (lost money in the first search, no valid accurate run: a trade filled after the strategy's own cut-off time (missing one-minute bars), so the accurate run does not count).

## FGBL

Euro-Bund. Capital for one contract: $6,522 (three times the initial margin of 8 December). 50 strategies ranked, none passed.

| # | Strategy | Result | Score | Sharpe, all years | Sharpe since 2024 | Test over time, 2021 to 2024 | Net a year | Net, all years | Largest drawdown | Calmar | Profit factor | Winners | Average trade | Trades | Trades a year | Longest losing streak | Minutes held, average | Size limit, one order | Bars |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | [NinjaBot Impulse Optimized][OpenImpulseOptimized-FGBL] | failed the test over time | **0.45** | 0.07 | 0.83 | -0.08 | $170 | $1,304 | $5,030 | 0.03 | 1.04 | 49% | $8.15 | 160 | 21 | 9 | 567 | 0 | 5 min |
| 2 | ATS Strategy 101v2 Optimized | failed the test over time | **0.40** | 0.20 | 0.59 | -0.17 | $634 | $4,865 | $12,630 | 0.05 | 1.11 | 48% | $23.62 | 206 | 27 | 6 | 665 | 0 | 90 min |
| 3 | ATS Strategy 134 Optimized | failed the test over time | **0.05** | 0.11 | -0.02 | -0.19 | $512 | $3,934 | $8,536 | 0.06 | 1.04 | 38% | $6.05 | 650 | 85 | 14 | 463 | 0 | 21 min |
| 4 | OrderFlox PressureFlow | failed the test over time | **0.03** | 0.21 | -0.14 | -0.40 | $539 | $4,138 | $5,234 | 0.10 | 1.07 | 49% | $10.56 | 392 | 51 | 7 | 307 | 0 | 1 min |
| 5 | ATS Strategy 159 Optimized | loses money | **-0.02** | -0.04 | 0.00 |  | -$128 | -$984 | $7,617 | -0.02 | 0.98 | 41% | -$1.63 | 604 | 79 | 10 | 159 | 0 | 8 min |
| 6 | ATS Strategy 5 Enhanced Optimized | failed the test over time | **-0.08** | 0.13 | -0.29 | -0.11 | $289 | $2,220 | $5,546 | 0.05 | 1.06 | 39% | $7.47 | 297 | 39 | 14 | 253 | 0 | 22 min |
| 7 | ATS Strategy 223 (published rules) | loses money | **-0.18** | -0.90 | 0.53 |  | -$1,152 | -$8,849 | $10,601 | -0.11 | 0.68 | 40% | -$22.81 | 388 | 51 | 12 | 142 | 0 | 1 min |
| 8 | ATS Strategy 4455 Optimized | loses money | **-0.43** | -0.19 | -0.68 |  | -$631 | -$4,844 | $8,385 | -0.08 | 0.93 | 41% | -$9.37 | 517 | 67 | 9 | 356 | 0 | 22 min |
| 9 | ATS Strategy 1 Enhanced Optimized | loses money | **-0.44** | -0.61 | -0.26 |  | -$1,361 | -$10,450 | $12,555 | -0.11 | 0.80 | 15% | -$16.53 | 632 | 82 | 27 | 125 | 0 | 28 min |
| 10 | ATS Strategy 287 (published rules) | loses money | **-0.49** | -0.50 | -0.48 |  | -$2,093 | -$16,073 | $17,571 | -0.12 | 0.90 | 42% | -$11.48 | 1,400 | 182 | 12 | 316 | 0 | 60 min |
| 11 | ATS Strategy 210A Optimized | loses money | **-0.54** | -0.31 | -0.76 |  | -$1,648 | -$12,652 | $17,951 | -0.09 | 0.94 | 44% | -$8.87 | 1,426 | 186 | 8 | 252 | 0 | 60 min |
| 12 | ATS Strategy 115 Optimized | loses money | **-0.60** | -0.66 | -0.54 |  | -$6,896 | -$52,949 | $62,242 | -0.11 | 0.90 | 43% | -$22.53 | 2,350 | 306 | 15 | 640 | 0 | 60 min |
| 13 | ATS Strategy 210B Optimized | loses money | **-0.63** | -0.38 | -0.88 |  | -$2,228 | -$17,104 | $18,835 | -0.12 | 0.92 | 42% | -$14.03 | 1,219 | 159 | 11 | 363 | 0 | 60 min |
| 14 | NinjaBot TS4 Optimized Hold-Limited | loses money | **-0.63** | -0.71 | -0.56 |  | -$2,240 | -$17,200 | $18,916 | -0.12 | 0.84 | 77% | -$17.43 | 987 | 129 | 8 | 139 | 0 | 1 min |
| 15 | ATS Strategy 120b Optimized *(standard fills)* | loses money | **-0.64** | -0.62 | -0.66 |  | -$3,754 | -$28,824 | $40,238 | -0.09 | 0.87 | 48% | -$29.26 | 985 | 128 | 12 | 418 | 0 | 80 min |
| 16 | ATS Strategy 120c Optimized *(standard fills)* | loses money | **-0.68** | -0.80 | -0.55 |  | -$6,418 | -$49,284 | $56,826 | -0.11 | 0.87 | 48% | -$25.58 | 1,927 | 251 | 10 | 372 | 0 | 100 min |
| 17 | ATS Strategy 185 (published rules) | loses money | **-0.86** | -0.58 | -1.14 |  | -$1,426 | -$10,946 | $14,244 | -0.10 | 0.78 | 43% | -$28.43 | 385 | 50 | 12 | 405 | 0 | 60 min |
| 18 | OrderFlox PressureFlow Optimized | loses money | **-0.93** | -0.87 | -1.00 |  | -$2,524 | -$19,381 | $22,381 | -0.11 | 0.79 | 32% | -$29.68 | 653 | 85 | 13 | 191 | 0 | 1 min |
| 19 | ATS Strategy 3 Enhanced (July) Optimized | loses money | **-0.95** | -0.64 | -1.26 |  | -$6,563 | -$50,391 | $56,442 | -0.12 | 0.90 | 42% | -$21.01 | 2,399 | 312 | 14 | 638 | 0 | 47 min |
| 20 | NinjaBot TS4 Optimized | loses money | **-0.98** | -1.21 | -0.76 |  | -$3,300 | -$25,341 | $25,535 | -0.13 | 0.77 | 68% | -$25.70 | 986 | 128 | 8 | 92 | 1 | 1 min |
| 21 | ATS Strategy 4 Enhanced Optimized | loses money | **-1.02** | -0.74 | -1.31 |  | -$2,195 | -$16,858 | $16,858 | -0.13 | 0.74 | 53% | -$27.06 | 623 | 81 | 7 | 150 | 0 | 55 min |
| 22 | OrderFlox MORB V2 Optimized | loses money | **-1.05** | -0.84 | -1.25 | -0.92 | -$4,691 | -$36,017 | $38,484 | -0.12 | 0.88 | 32% | -$18.65 | 1,931 | 251 | 16 | 274 | 0 | 1 min |
| 23 | ATS Strategy 120a Optimized | loses money | **-1.21** | -1.01 | -1.40 |  | -$8,009 | -$61,499 | $67,275 | -0.12 | 0.85 | 59% | -$31.78 | 1,935 | 252 | 7 | 435 | 0 | 60 min |
| 24 | OrderFlox VBreak1 | loses money | **-1.21** | -0.60 | -1.82 | -0.91 | -$2,580 | -$19,814 | $24,999 | -0.10 | 0.89 | 47% | -$19.27 | 1,028 | 134 | 9 | 360 | 0 | 1 min |
| 25 | OrderFlox MORB V2 | loses money | **-1.22** | -1.43 | -1.01 |  | -$7,281 | -$55,904 | $56,000 | -0.13 | 0.81 | 27% | -$28.91 | 1,934 | 252 | 27 | 201 | 0 | 1 min |
| 26 | ATS Strategy 2 Enhanced Optimized | loses money | **-1.33** | -1.25 | -1.40 |  | -$925 | -$7,106 | $7,307 | -0.13 | 0.63 | 49% | -$28.89 | 246 | 32 | 7 | 67 | 0 | 75 min |
| 27 | NinjaBot Momentum Optimized | loses money | **-1.37** | -1.12 | -1.61 |  | -$2,619 | -$20,114 | $20,915 | -0.13 | 0.77 | 46% | -$21.86 | 920 | 120 | 7 | 54 | 2 | 15 min |
| 28 | OrderFlox MORB V1 | loses money | **-1.56** | -1.62 | -1.50 |  | -$6,907 | -$53,034 | $53,166 | -0.13 | 0.79 | 27% | -$27.44 | 1,933 | 252 | 15 | 187 | 0 | 1 min |
| 29 | OrderFlox MORB V1 Optimized | loses money | **-1.56** | -1.62 | -1.50 |  | -$6,907 | -$53,034 | $53,166 | -0.13 | 0.79 | 27% | -$27.44 | 1,933 | 252 | 15 | 187 | 0 | 1 min |
| 30 | NinjaBot Volatility Optimized | loses money | **-1.62** | -1.44 | -1.80 |  | -$6,605 | -$50,715 | $51,232 | -0.13 | 0.77 | 33% | -$26.36 | 1,924 | 251 | 16 | 103 | 4 | 5 min |
| 31 | ATS Strategy 182 (published rules) | loses money | **-1.63** | -1.29 | -1.98 |  | -$2,667 | -$20,475 | $21,793 | -0.12 | 0.66 | 40% | -$28.05 | 730 | 95 | 12 | 125 | 0 | 60 min |
| 32 | OrderFlox VBreak1 Optimized | loses money | **-1.64** | -0.95 | -2.33 |  | -$3,144 | -$24,143 | $27,822 | -0.11 | 0.83 | 38% | -$25.33 | 953 | 124 | 11 | 236 | 0 | 1 min |
| 33 | ATS Strategy 184 (published rules) | loses money | **-1.67** | -1.20 | -2.15 |  | -$2,312 | -$17,749 | $18,535 | -0.12 | 0.57 | 38% | -$47.33 | 375 | 49 | 15 | 246 | 0 | 60 min |
| 34 | NinjaBot Range Optimized | loses money | **-1.69** | -1.72 | -1.66 |  | -$5,023 | -$38,573 | $38,940 | -0.13 | 0.71 | 54% | -$32.39 | 1,191 | 155 | 9 | 81 | 2 | 5 min |
| 35 | OrderFlox MORB V2 Overnight Optimized | loses money | **-1.79** | -1.66 | -1.92 | -1.28 | -$6,316 | -$48,498 | $48,498 | -0.13 | 0.75 | 31% | -$29.46 | 1,646 | 214 | 18 | 129 | 3 | 1 min |
| 36 | NinjaBot Trend Optimized | loses money | **-2.00** | -1.52 | -2.48 |  | -$5,060 | -$38,854 | $39,304 | -0.13 | 0.72 | 42% | -$27.59 | 1,408 | 183 | 11 | 56 | 2 | 15 min |
| 37 | ATS Strategy 112 Optimized | loses money | **-2.10** | -2.09 | -2.10 |  | -$542 | -$4,164 | $4,374 | -0.12 | 0.39 | 10% | -$23.52 | 177 | 23 | 39 | 6 | 0 | 8 min |
| 38 | ATS Strategy 130 Optimized | loses money | **-2.36** | -2.05 | -2.68 |  | -$559 | -$4,289 | $4,513 | -0.12 | 0.32 | 27% | -$26.80 | 160 | 21 | 21 | 9 | 6 | 7 min |
| 39 | NinjaBot Volatility Optimized Hold-Limited | loses money | **-2.87** | -2.65 | -3.09 |  | -$7,418 | -$56,959 | $57,008 | -0.13 | 0.62 | 61% | -$29.81 | 1,911 | 249 | 10 | 40 | 2 | 5 min |
| 40 | NinjaBot Momentum | loses money | **-2.90** | -2.81 | -2.98 |  | -$3,419 | -$26,257 | $26,461 | -0.13 | 0.57 | 41% | -$28.29 | 928 | 121 | 14 | 27 | 2 | 15 min |
| 41 | NinjaBot Volatility | loses money | **-3.13** | -2.92 | -3.35 |  | -$6,450 | -$49,529 | $49,593 | -0.13 | 0.57 | 55% | -$29.59 | 1,674 | 218 | 12 | 33 | 2 | 5 min |
| 42 | ATS Strategy 131 Optimized | loses money | **-3.38** | -3.03 | -3.73 |  | -$3,534 | -$27,138 | $27,182 | -0.13 | 0.50 | 34% | -$26.61 | 1,020 | 133 | 15 | 16 | 2 | 16 min |
| 43 | NinjaBot Impulse | loses money | **-4.55** | -4.73 | -4.37 |  | -$2,605 | -$20,000 | $20,008 | -0.13 | 0.16 | 64% | -$28.90 | 692 | 90 | 5 | 6 | 2 | 5 min |
| 44 | NinjaBot Trend | loses money | **-4.90** | -5.16 | -4.64 |  | -$6,466 | -$49,652 | $49,757 | -0.13 | 0.43 | 32% | -$33.75 | 1,471 | 192 | 15 | 22 | 2 | 15 min |
| 45 | OrderFlox VBreak2 Optimized | loses money | **-6.00** | -5.90 | -6.10 |  | -$12,767 | -$98,030 | $98,191 | -0.13 | 0.49 | 32% | -$26.47 | 3,704 | 482 | 20 | 24 | 0 | 1 min |
| 46 | ATS Strategy 3 Enhanced Optimized | loses money | **-8.12** | -7.98 | -8.26 |  | -$10,615 | -$81,506 | $81,617 | -0.13 | 0.42 | 39% | -$29.83 | 2,732 | 356 | 18 | 17 | 6 | 135 min |
| 47 | OrderFlox VBreak2 | loses money | **-10.27** | -10.15 | -10.40 |  | -$35,664 | -$273,846 | $274,211 | -0.13 | 0.52 | 61% | -$23.60 | 11,604 | 1,511 | 15 | 27 | 0 | 1 min |
| 48 | NinjaBot TS4 | loses money | **-10.99** | -11.24 | -10.75 |  | -$13,046 | -$100,178 | $100,198 | -0.13 | 0.11 | 37% | -$25.98 | 3,856 | 502 | 11 | 4 | 2 | 1 min |
| 49 | ATS Strategy 133 Optimized | loses money | **-12.07** | -11.87 | -12.27 |  | -$3,965 | -$30,443 | $30,443 | -0.13 | 0.09 | 14% | -$29.67 | 1,026 | 134 | 32 | 1 | 6 | 124 min |
| 50 | ATS Strategy 292 (published rules) | loses money | **-21.82** | -17.16 | -26.47 |  | -$32,342 | -$248,342 | $248,342 | -0.13 | 0.33 | 18% | -$28.25 | 8,791 | 1,145 | 48 | 6 | 6 | 1 min |

Not ranked: ATS Strategy 120a Enhanced Optimized (no setting trades at least 20 times a year). NinjaBot Range and OrderFlox MORB V1 Overnight Optimized (lost money in the first search, no valid accurate run: a trade filled after the strategy's own cut-off time (missing one-minute bars), so the accurate run does not count). OrderFlox VORB and OrderFlox VORB Optimized (needs 120 earlier days with every one-minute bar of its trading window; the data has only 22 before 2021).

## CL

Crude Oil (WTI). Capital for one contract: $25,621 (three times the initial margin of 8 December). 54 strategies ranked, 4 passed.

| # | Strategy | Result | Score | Sharpe, all years | Sharpe since 2024 | Test over time, 2021 to 2024 | Net a year | Net, all years | Largest drawdown | Calmar | Profit factor | Winners | Average trade | Trades | Trades a year | Longest losing streak | Minutes held, average | Size limit, one order | Bars |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | [OrderFlox PressureFlow][OpenPressureFlow-CL] | **passed**, size limit 0 | **0.78** | 0.75 | 0.81 | 1.01 | $4,562 | $31,625 | $5,214 | 0.87 | 1.22 | 43% | $48.95 | 646 | 93 | 14 | 90 | 0 | 1 min |
| 2 | [ATS Strategy 182 (published rules)][Strategy182PortfolioAcceleration-CL] | **passed**, size limit 0 | **0.44** | 0.34 | 0.54 | 0.03 | $3,526 | $24,443 | $22,033 | 0.16 | 1.11 | 48% | $27.13 | 901 | 130 | 11 | 276 | 0 | 60 min |
| 3 | [ATS Strategy 134 Optimized][Strategy134Optimized-CL] | **passed**, size limit 0 | **0.39** | 0.40 | 0.39 | 0.22 | $3,884 | $26,923 | $14,038 | 0.28 | 1.12 | 40% | $36.88 | 730 | 105 | 9 | 269 | 0 | 21 min |
| 4 | [OrderFlox PressureFlow Optimized][OpenPressureFlowOptimized-CL] | **passed**, size limit 0 | **-0.26** | 0.01 | -0.53 | 0.18 | $40 | $274 | $16,261 | 0.00 | 1.00 | 42% | $0.65 | 423 | 61 | 8 | 123 | 0 | 1 min |
| 5 | ATS Strategy 4455 Optimized | failed the test over time | **1.81** | 0.93 | 2.69 | -0.38 | $1,552 | $10,756 | $3,215 | 0.48 | 2.15 | 96% | $48.89 | 220 | 32 | 1 | 189 | 0 | 22 min |
| 6 | NinjaBot Impulse Optimized | failed the test over time | **0.98** | 0.76 | 1.21 | -0.51 | $7,895 | $54,733 | $9,303 | 0.85 | 1.28 | 47% | $103.08 | 531 | 77 | 10 | 310 | 0 | 5 min |
| 7 | ATS Strategy 185 (published rules) | failed the test over time | **0.88** | 0.57 | 1.19 | -1.34 | $4,334 | $30,048 | $15,872 | 0.27 | 1.20 | 48% | $45.25 | 664 | 96 | 9 | 262 | 0 | 60 min |
| 8 | ATS Strategy 184 (published rules) | failed the test over time | **0.79** | 0.49 | 1.09 | -0.32 | $3,316 | $22,989 | $12,084 | 0.27 | 1.20 | 49% | $45.80 | 502 | 72 | 7 | 266 | 0 | 60 min |
| 9 | ATS Strategy 1 Enhanced Optimized | failed the test over time | **0.56** | 0.26 | 0.86 | -1.12 | $3,005 | $20,831 | $23,787 | 0.13 | 1.06 | 38% | $20.60 | 1,011 | 146 | 14 | 284 | 0 | 28 min |
| 10 | OrderFlox VBreak1 Optimized | failed the test over time | **0.55** | 0.33 | 0.77 | -0.02 | $2,045 | $14,177 | $12,847 | 0.16 | 1.12 | 49% | $37.71 | 376 | 54 | 8 | 202 | 0 | 1 min |
| 11 | ATS Strategy 101v2 Optimized | failed the test over time | **0.25** | 0.23 | 0.27 | -0.15 | $1,902 | $13,189 | $12,765 | 0.15 | 1.08 | 50% | $27.71 | 476 | 69 | 8 | 373 | 0 | 90 min |
| 12 | ATS Strategy 4 Enhanced Optimized | failed the test over time | **0.25** | 0.10 | 0.39 | -0.05 | $546 | $3,784 | $9,616 | 0.06 | 1.05 | 73% | $10.20 | 371 | 54 | 3 | 157 | 0 | 55 min |
| 13 | ATS Strategy 120a Enhanced Optimized | loses money | **0.15** | -0.28 | 0.59 | -0.70 | -$5,572 | -$38,628 | $87,467 | -0.06 | 0.95 | 51% | -$22.14 | 1,745 | 252 | 9 | 361 | 0 | 60 min |
| 14 | ATS Strategy 120b Optimized *(standard fills)* | loses money | **0.01** | -0.33 | 0.35 |  | -$3,407 | -$23,620 | $63,536 | -0.05 | 0.93 | 65% | -$21.65 | 1,091 | 157 | 6 | 174 | 0 | 80 min |
| 15 | ATS Strategy 120c Optimized *(standard fills)* | loses money | **-0.02** | -0.34 | 0.30 |  | -$6,205 | -$43,017 | $98,498 | -0.06 | 0.95 | 48% | -$20.65 | 2,083 | 300 | 9 | 277 | 0 | 100 min |
| 16 | NinjaBot Trend Optimized | loses money | **-0.03** | -0.28 | 0.22 |  | -$2,002 | -$13,877 | $20,289 | -0.10 | 0.94 | 44% | -$14.97 | 927 | 134 | 12 | 58 | 1 | 15 min |
| 17 | OrderFlox VBreak1 | loses money | **-0.03** | -0.35 | 0.29 |  | -$3,278 | -$22,727 | $47,242 | -0.07 | 0.91 | 48% | -$34.28 | 663 | 96 | 10 | 244 | 0 | 1 min |
| 18 | ATS Strategy 2 Enhanced Optimized | loses money | **-0.05** | -0.08 | -0.03 |  | -$277 | -$1,922 | $7,407 | -0.04 | 0.98 | 50% | -$3.70 | 519 | 75 | 7 | 105 | 0 | 75 min |
| 19 | ATS Strategy 115 Optimized | loses money | **-0.07** | -0.09 | -0.04 |  | -$2,300 | -$15,947 | $48,586 | -0.05 | 0.99 | 41% | -$5.45 | 2,925 | 422 | 12 | 317 | 0 | 60 min |
| 20 | ATS Strategy 159 Optimized | loses money | **-0.16** | -0.27 | -0.04 |  | -$2,220 | -$15,392 | $29,569 | -0.08 | 0.89 | 46% | -$22.31 | 690 | 100 | 8 | 159 | 0 | 8 min |
| 21 | ATS Strategy 210A Optimized | loses money | **-0.17** | -0.36 | 0.02 |  | -$4,042 | -$28,021 | $42,315 | -0.10 | 0.94 | 45% | -$15.75 | 1,779 | 257 | 9 | 177 | 0 | 60 min |
| 22 | ATS Strategy 223 (published rules) | failed the test over time | **-0.17** | 0.27 | -0.61 | -0.51 | $814 | $5,642 | $7,606 | 0.11 | 1.12 | 50% | $16.17 | 349 | 50 | 5 | 60 | 0 | 1 min |
| 23 | OrderFlox VORB Optimized | loses money | **-0.25** | -0.32 | -0.18 |  | -$2,979 | -$20,651 | $34,297 | -0.09 | 0.94 | 28% | -$13.51 | 1,528 | 220 | 16 | 95 | 0 | 1 min |
| 24 | ATS Strategy 5 Enhanced Optimized | loses money | **-0.25** | -0.25 | -0.25 |  | -$2,936 | -$20,356 | $44,673 | -0.07 | 0.94 | 32% | -$21.16 | 962 | 139 | 15 | 234 | 0 | 22 min |
| 25 | ATS Strategy 210B Optimized | loses money | **-0.25** | -0.33 | -0.18 |  | -$3,613 | -$25,047 | $37,412 | -0.10 | 0.94 | 45% | -$16.20 | 1,546 | 223 | 8 | 211 | 0 | 60 min |
| 26 | OrderFlox MORB V1 Overnight Optimized | loses money | **-0.32** | -0.44 | -0.20 |  | -$1,724 | -$11,954 | $16,225 | -0.11 | 0.88 | 20% | -$22.30 | 536 | 77 | 26 | 65 | 0 | 2 min |
| 27 | ATS Strategy 287 (published rules) | loses money | **-0.37** | -0.36 | -0.38 |  | -$5,875 | -$40,727 | $92,842 | -0.06 | 0.93 | 40% | -$21.59 | 1,886 | 272 | 12 | 322 | 0 | 60 min |
| 28 | NinjaBot Volatility Optimized | loses money | **-0.38** | -0.10 | -0.65 |  | -$1,439 | -$9,978 | $44,233 | -0.03 | 0.99 | 38% | -$3.86 | 2,587 | 373 | 20 | 111 | 0 | 5 min |
| 29 | ATS Strategy 120a Optimized | loses money | **-0.38** | -0.60 | -0.16 |  | -$12,673 | -$87,853 | $106,556 | -0.12 | 0.92 | 45% | -$41.85 | 2,099 | 303 | 17 | 378 | 0 | 60 min |
| 30 | OrderFlox MORB V2 Overnight Optimized | loses money | **-0.42** | -0.44 | -0.40 |  | -$5,051 | -$35,016 | $41,605 | -0.12 | 0.92 | 41% | -$27.12 | 1,291 | 186 | 14 | 189 | 0 | 1 min |
| 31 | NinjaBot TS4 Optimized | loses money | **-0.45** | -0.58 | -0.32 |  | -$5,265 | -$36,499 | $50,896 | -0.10 | 0.91 | 70% | -$22.97 | 1,589 | 229 | 4 | 74 | 0 | 1 min |
| 32 | NinjaBot Momentum Optimized | loses money | **-0.49** | -0.65 | -0.32 |  | -$3,427 | -$23,759 | $26,480 | -0.13 | 0.84 | 44% | -$34.19 | 695 | 100 | 11 | 42 | 1 | 15 min |
| 33 | OrderFlox MORB V2 | loses money | **-0.52** | -0.71 | -0.33 |  | -$5,598 | -$38,807 | $44,615 | -0.13 | 0.88 | 24% | -$22.26 | 1,743 | 251 | 20 | 103 | 0 | 1 min |
| 34 | ATS Strategy 3 Enhanced (July) Optimized | loses money | **-0.56** | -0.89 | -0.23 |  | -$18,567 | -$128,717 | $150,435 | -0.12 | 0.87 | 43% | -$56.73 | 2,269 | 327 | 12 | 333 | 0 | 47 min |
| 35 | OrderFlox MORB V2 Optimized | loses money | **-0.58** | -0.80 | -0.36 |  | -$6,507 | -$45,107 | $55,571 | -0.12 | 0.86 | 24% | -$25.88 | 1,743 | 251 | 20 | 113 | 0 | 1 min |
| 36 | OrderFlox VORB | loses money | **-0.58** | -0.34 | -0.83 |  | -$4,419 | -$30,633 | $82,964 | -0.05 | 0.94 | 35% | -$19.97 | 1,534 | 221 | 17 | 134 | 0 | 1 min |
| 37 | ATS Strategy 131 Optimized | loses money | **-0.72** | -0.70 | -0.74 |  | -$1,881 | -$13,042 | $15,328 | -0.12 | 0.85 | 41% | -$12.96 | 1,006 | 145 | 12 | 20 | 0 | 16 min |
| 38 | ATS Strategy 112 Optimized | loses money | **-0.75** | -0.69 | -0.82 |  | -$1,096 | -$7,601 | $10,764 | -0.10 | 0.76 | 14% | -$24.92 | 305 | 44 | 40 | 44 | 0 | 8 min |
| 39 | NinjaBot Trend | loses money | **-0.76** | -1.01 | -0.50 |  | -$4,292 | -$29,752 | $30,248 | -0.14 | 0.84 | 44% | -$24.73 | 1,203 | 174 | 18 | 32 | 0 | 15 min |
| 40 | NinjaBot Range Optimized | loses money | **-0.76** | -0.90 | -0.61 |  | -$12,449 | -$86,304 | $109,135 | -0.11 | 0.91 | 55% | -$18.13 | 4,761 | 687 | 9 | 111 | 0 | 5 min |
| 41 | NinjaBot TS4 Optimized Hold-Limited | loses money | **-0.87** | -1.01 | -0.74 |  | -$8,777 | -$60,850 | $73,560 | -0.12 | 0.83 | 76% | -$37.89 | 1,606 | 232 | 4 | 70 | 0 | 1 min |
| 42 | NinjaBot Volatility Optimized Hold-Limited | loses money | **-1.18** | -1.09 | -1.28 |  | -$8,809 | -$61,069 | $67,103 | -0.13 | 0.87 | 73% | -$18.66 | 3,273 | 472 | 6 | 22 | 1 | 5 min |
| 43 | OrderFlox VBreak2 | loses money | **-1.25** | -1.47 | -1.02 |  | -$9,242 | -$64,071 | $68,519 | -0.13 | 0.84 | 58% | -$23.85 | 2,686 | 387 | 14 | 45 | 0 | 1 min |
| 44 | OrderFlox MORB V1 | loses money | **-1.30** | -1.54 | -1.07 |  | -$7,871 | -$54,567 | $56,189 | -0.14 | 0.72 | 18% | -$31.31 | 1,743 | 251 | 45 | 54 | 0 | 1 min |
| 45 | OrderFlox MORB V1 Optimized | loses money | **-1.30** | -1.54 | -1.07 |  | -$7,871 | -$54,567 | $56,189 | -0.14 | 0.72 | 18% | -$31.31 | 1,743 | 251 | 45 | 54 | 0 | 1 min |
| 46 | OrderFlox VBreak2 Optimized | loses money | **-1.38** | -1.58 | -1.18 |  | -$5,656 | -$39,209 | $39,948 | -0.14 | 0.73 | 43% | -$35.16 | 1,115 | 161 | 12 | 39 | 0 | 1 min |
| 47 | NinjaBot Momentum | loses money | **-1.46** | -1.72 | -1.21 |  | -$7,073 | -$49,032 | $52,252 | -0.14 | 0.71 | 41% | -$58.72 | 835 | 120 | 11 | 34 | 1 | 15 min |
| 48 | ATS Strategy 3 Enhanced Optimized | loses money | **-1.85** | -2.06 | -1.63 |  | -$9,687 | -$67,159 | $67,810 | -0.14 | 0.82 | 42% | -$22.71 | 2,957 | 427 | 17 | 38 | 0 | 135 min |
| 49 | ATS Strategy 130 Optimized | loses money | **-1.96** | -1.43 | -2.50 |  | -$2,242 | -$15,540 | $17,101 | -0.13 | 0.63 | 38% | -$38.18 | 407 | 59 | 17 | 20 | 0 | 7 min |
| 50 | NinjaBot Volatility | loses money | **-2.09** | -1.78 | -2.40 |  | -$5,089 | -$35,282 | $37,156 | -0.14 | 0.71 | 43% | -$22.27 | 1,584 | 228 | 11 | 5 | 1 | 5 min |
| 51 | NinjaBot Impulse | loses money | **-2.43** | -2.72 | -2.14 |  | -$7,785 | -$53,969 | $55,238 | -0.14 | 0.65 | 78% | -$23.06 | 2,340 | 338 | 5 | 14 | 0 | 5 min |
| 52 | NinjaBot TS4 | loses money | **-3.72** | -3.44 | -3.99 |  | -$10,034 | -$69,564 | $70,146 | -0.14 | 0.62 | 77% | -$23.00 | 3,025 | 436 | 6 | 7 | 0 | 1 min |
| 53 | ATS Strategy 292 (published rules) | loses money | **-4.64** | -4.57 | -4.72 |  | -$27,853 | -$193,092 | $193,092 | -0.14 | 0.70 | 29% | -$21.08 | 9,162 | 1,322 | 29 | 6 | 0 | 1 min |
| 54 | ATS Strategy 133 Optimized | loses money | **-16.11** | -16.30 | -15.92 | -10.78 | -$14,668 | -$101,684 | $101,684 | -0.14 | 0.18 | 6% | -$27.24 | 3,733 | 538 | 89 | 1 | 0 | 124 min |

Not ranked: NinjaBot Range (no setting trades at least 20 times a year).

## FGBM

Euro-Bobl. Capital for one contract: $3,587 (three times the initial margin of 8 December). 51 strategies ranked, none passed.

| # | Strategy | Result | Score | Sharpe, all years | Sharpe since 2024 | Test over time, 2021 to 2024 | Net a year | Net, all years | Largest drawdown | Calmar | Profit factor | Winners | Average trade | Trades | Trades a year | Longest losing streak | Minutes held, average | Size limit, one order | Bars |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | [ATS Strategy 101v2 Optimized][Strategy101v2Optimized-FGBM] | loses money | **-0.43** | -0.56 | -0.29 |  | -$1,155 | -$8,871 | $12,092 | -0.10 | 0.78 | 44% | -$25.49 | 348 | 45 | 9 | 709 | 0 | 90 min |
| 2 | ATS Strategy 134 Optimized | loses money | **-0.78** | -0.64 | -0.92 |  | -$1,054 | -$8,093 | $9,286 | -0.11 | 0.71 | 37% | -$28.60 | 283 | 37 | 10 | 543 | 0 | 21 min |
| 3 | ATS Strategy 159 Optimized | loses money | **-0.85** | -1.70 | 0.00 |  | -$1,310 | -$10,060 | $10,943 | -0.12 | 0.39 | 19% | -$26.06 | 386 | 50 | 22 | 145 | 0 | 8 min |
| 4 | OrderFlox PressureFlow | loses money | **-1.05** | -0.57 | -1.53 | -1.26 | -$664 | -$5,097 | $6,191 | -0.11 | 0.80 | 45% | -$15.83 | 322 | 42 | 11 | 287 | 0 | 1 min |
| 5 | ATS Strategy 210B Optimized | loses money | **-1.07** | -0.74 | -1.40 |  | -$2,107 | -$16,179 | $16,290 | -0.13 | 0.83 | 36% | -$14.60 | 1,108 | 144 | 12 | 359 | 0 | 60 min |
| 6 | NinjaBot Impulse Optimized | loses money | **-1.08** | -0.81 | -1.36 |  | -$1,328 | -$10,195 | $10,870 | -0.12 | 0.74 | 32% | -$26.27 | 388 | 51 | 10 | 426 | 0 | 5 min |
| 7 | ATS Strategy 120b Optimized *(standard fills)* | loses money | **-1.19** | -1.03 | -1.35 |  | -$2,944 | -$22,605 | $24,340 | -0.12 | 0.78 | 46% | -$23.47 | 963 | 125 | 12 | 422 | 0 | 80 min |
| 8 | NinjaBot TS4 Optimized Hold-Limited | loses money | **-1.21** | -1.33 | -1.08 |  | -$2,057 | -$15,796 | $15,970 | -0.13 | 0.70 | 77% | -$16.13 | 979 | 127 | 5 | 148 | 0 | 1 min |
| 9 | ATS Strategy 210A Optimized | loses money | **-1.29** | -0.92 | -1.65 |  | -$2,500 | -$19,194 | $19,305 | -0.13 | 0.80 | 35% | -$16.29 | 1,178 | 153 | 17 | 326 | 0 | 60 min |
| 10 | ATS Strategy 2 Enhanced Optimized | loses money | **-1.34** | -1.37 | -1.30 |  | -$553 | -$4,245 | $4,362 | -0.13 | 0.59 | 55% | -$17.12 | 248 | 32 | 10 | 96 | 0 | 75 min |
| 11 | ATS Strategy 1 Enhanced Optimized | loses money | **-1.38** | -1.34 | -1.42 |  | -$2,795 | -$21,465 | $22,687 | -0.12 | 0.64 | 32% | -$31.52 | 681 | 89 | 14 | 325 | 0 | 28 min |
| 12 | ATS Strategy 5 Enhanced Optimized | loses money | **-1.42** | -1.49 | -1.35 |  | -$1,656 | -$12,716 | $12,757 | -0.13 | 0.50 | 34% | -$39.37 | 323 | 42 | 19 | 224 | 0 | 22 min |
| 13 | NinjaBot TS4 Optimized | loses money | **-1.44** | -1.52 | -1.35 |  | -$1,983 | -$15,226 | $15,350 | -0.13 | 0.69 | 70% | -$15.54 | 980 | 128 | 5 | 98 | 0 | 1 min |
| 14 | ATS Strategy 185 (published rules) | loses money | **-1.46** | -1.09 | -1.82 |  | -$1,503 | -$11,543 | $12,574 | -0.12 | 0.61 | 35% | -$29.98 | 385 | 50 | 16 | 405 | 0 | 60 min |
| 15 | ATS Strategy 4 Enhanced Optimized | loses money | **-1.49** | -1.17 | -1.81 |  | -$1,526 | -$11,714 | $11,826 | -0.13 | 0.57 | 35% | -$20.16 | 581 | 76 | 16 | 152 | 0 | 55 min |
| 16 | ATS Strategy 223 (published rules) | loses money | **-1.49** | -1.90 | -1.09 |  | -$1,148 | -$8,814 | $8,904 | -0.13 | 0.39 | 24% | -$22.72 | 388 | 51 | 17 | 91 | 0 | 1 min |
| 17 | ATS Strategy 120c Optimized *(standard fills)* | loses money | **-1.68** | -1.63 | -1.74 |  | -$6,315 | -$48,489 | $49,213 | -0.13 | 0.74 | 44% | -$25.16 | 1,927 | 251 | 11 | 370 | 0 | 100 min |
| 18 | OrderFlox PressureFlow Optimized | loses money | **-1.69** | -1.19 | -2.19 |  | -$1,608 | -$12,345 | $12,620 | -0.13 | 0.70 | 30% | -$22.01 | 561 | 73 | 17 | 213 | 0 | 1 min |
| 19 | ATS Strategy 4455 Optimized | loses money | **-1.78** | -1.39 | -2.17 |  | -$2,538 | -$19,491 | $19,835 | -0.13 | 0.52 | 31% | -$35.31 | 552 | 72 | 18 | 363 | 0 | 22 min |
| 20 | ATS Strategy 287 (published rules) | loses money | **-1.79** | -1.62 | -1.96 |  | -$3,872 | -$29,728 | $30,043 | -0.13 | 0.70 | 34% | -$19.99 | 1,487 | 194 | 14 | 294 | 0 | 60 min |
| 21 | ATS Strategy 115 Optimized | loses money | **-1.85** | -1.76 | -1.94 |  | -$8,807 | -$67,628 | $69,345 | -0.13 | 0.74 | 40% | -$27.37 | 2,471 | 322 | 14 | 609 | 0 | 60 min |
| 22 | ATS Strategy 120a Optimized | loses money | **-1.94** | -1.74 | -2.15 |  | -$7,340 | -$56,363 | $57,993 | -0.13 | 0.75 | 48% | -$29.13 | 1,935 | 252 | 15 | 542 | 0 | 60 min |
| 23 | ATS Strategy 3 Enhanced (July) Optimized | loses money | **-2.00** | -1.71 | -2.29 |  | -$8,756 | -$67,233 | $67,607 | -0.13 | 0.74 | 40% | -$28.24 | 2,381 | 310 | 15 | 642 | 0 | 47 min |
| 24 | OrderFlox VBreak1 | loses money | **-2.03** | -1.56 | -2.50 | -1.31 | -$3,299 | -$25,332 | $26,012 | -0.13 | 0.72 | 40% | -$25.46 | 995 | 130 | 12 | 361 | 0 | 1 min |
| 25 | ATS Strategy 184 (published rules) | loses money | **-2.26** | -1.71 | -2.80 |  | -$1,766 | -$13,561 | $13,709 | -0.13 | 0.45 | 27% | -$36.16 | 375 | 49 | 16 | 246 | 0 | 60 min |
| 26 | OrderFlox VBreak1 Optimized | loses money | **-2.71** | -2.28 | -3.13 |  | -$3,659 | -$28,093 | $28,557 | -0.13 | 0.63 | 33% | -$30.67 | 916 | 119 | 12 | 251 | 0 | 1 min |
| 27 | ATS Strategy 182 (published rules) | loses money | **-2.74** | -2.18 | -3.31 |  | -$2,517 | -$19,328 | $19,793 | -0.13 | 0.49 | 31% | -$26.48 | 730 | 95 | 13 | 125 | 0 | 60 min |
| 28 | OrderFlox MORB V2 Optimized | loses money | **-2.98** | -2.89 | -3.06 | -2.59 | -$7,231 | -$55,524 | $55,854 | -0.13 | 0.65 | 29% | -$28.74 | 1,932 | 252 | 21 | 263 | 0 | 1 min |
| 29 | NinjaBot Range Optimized | loses money | **-2.99** | -2.62 | -3.37 |  | -$3,555 | -$27,298 | $27,339 | -0.13 | 0.54 | 48% | -$29.42 | 928 | 121 | 11 | 89 | 1 | 5 min |
| 30 | NinjaBot Momentum Optimized | loses money | **-3.25** | -2.73 | -3.77 |  | -$3,296 | -$25,307 | $25,593 | -0.13 | 0.50 | 33% | -$26.72 | 947 | 123 | 15 | 59 | 1 | 15 min |
| 31 | OrderFlox MORB V2 | loses money | **-3.35** | -3.61 | -3.09 |  | -$7,797 | -$59,867 | $60,174 | -0.13 | 0.59 | 23% | -$30.97 | 1,933 | 252 | 22 | 168 | 0 | 1 min |
| 32 | ATS Strategy 112 Optimized | loses money | **-3.47** | -3.46 | -3.48 |  | -$608 | -$4,670 | $4,722 | -0.13 | 0.14 | 5% | -$25.66 | 182 | 24 | 43 | 4 | 1 | 8 min |
| 33 | NinjaBot Trend Optimized | loses money | **-3.50** | -3.10 | -3.90 |  | -$4,498 | -$34,536 | $34,696 | -0.13 | 0.46 | 31% | -$31.28 | 1,104 | 144 | 17 | 61 | 1 | 15 min |
| 34 | OrderFlox MORB V1 | loses money | **-3.62** | -3.78 | -3.45 |  | -$7,631 | -$58,592 | $58,817 | -0.13 | 0.59 | 25% | -$30.31 | 1,933 | 252 | 18 | 197 | 0 | 1 min |
| 35 | OrderFlox MORB V1 Optimized | loses money | **-3.62** | -3.78 | -3.45 |  | -$7,631 | -$58,592 | $58,817 | -0.13 | 0.59 | 25% | -$30.31 | 1,933 | 252 | 18 | 197 | 0 | 1 min |
| 36 | OrderFlox MORB V2 Overnight Optimized | loses money | **-3.72** | -3.49 | -3.96 | -2.93 | -$5,236 | -$40,203 | $40,472 | -0.13 | 0.49 | 28% | -$33.17 | 1,212 | 158 | 27 | 136 | 3 | 1 min |
| 37 | ATS Strategy 130 Optimized | loses money | **-3.86** | -3.82 | -3.89 |  | -$806 | -$6,185 | $6,194 | -0.13 | 0.09 | 11% | -$32.90 | 188 | 24 | 29 | 9 | 3 | 7 min |
| 38 | NinjaBot Volatility Optimized | loses money | **-3.97** | -3.53 | -4.41 |  | -$7,668 | -$58,878 | $58,969 | -0.13 | 0.53 | 28% | -$30.55 | 1,927 | 251 | 24 | 102 | 2 | 5 min |
| 39 | ATS Strategy 131 Optimized | loses money | **-4.65** | -4.47 | -4.83 |  | -$2,884 | -$22,142 | $22,174 | -0.13 | 0.27 | 23% | -$27.57 | 803 | 105 | 26 | 16 | 1 | 16 min |
| 40 | NinjaBot Momentum | loses money | **-4.79** | -4.85 | -4.72 |  | -$3,265 | -$25,072 | $25,078 | -0.13 | 0.34 | 35% | -$27.16 | 923 | 120 | 15 | 34 | 1 | 15 min |
| 41 | NinjaBot Range | loses money | **-5.55** | -5.09 | -6.01 |  | -$10,180 | -$78,171 | $78,372 | -0.13 | 0.49 | 40% | -$28.01 | 2,791 | 363 | 13 | 78 | 1 | 5 min |
| 42 | NinjaBot Volatility Optimized Hold-Limited | loses money | **-5.55** | -5.40 | -5.70 |  | -$7,155 | -$54,941 | $54,941 | -0.13 | 0.34 | 41% | -$28.78 | 1,909 | 249 | 23 | 40 | 1 | 5 min |
| 43 | NinjaBot Volatility | loses money | **-6.02** | -5.61 | -6.43 |  | -$6,077 | -$46,662 | $46,679 | -0.13 | 0.30 | 36% | -$27.87 | 1,674 | 218 | 29 | 33 | 1 | 5 min |
| 44 | NinjaBot Impulse | loses money | **-6.04** | -6.03 | -6.04 |  | -$2,253 | -$17,296 | $17,296 | -0.13 | 0.02 | 6% | -$25.74 | 672 | 88 | 121 | 10 | 1 | 5 min |
| 45 | OrderFlox VBreak2 Optimized | loses money | **-8.19** | -8.13 | -8.24 |  | -$12,986 | -$99,711 | $99,711 | -0.13 | 0.25 | 15% | -$28.19 | 3,537 | 461 | 39 | 28 | 0 | 1 min |
| 46 | NinjaBot Trend | loses money | **-9.09** | -9.20 | -8.98 |  | -$6,015 | -$46,183 | $46,183 | -0.13 | 0.21 | 19% | -$31.27 | 1,477 | 192 | 68 | 27 | 1 | 15 min |
| 47 | ATS Strategy 133 Optimized | loses money | **-13.28** | -13.36 | -13.21 |  | -$3,919 | -$30,094 | $30,094 | -0.13 | 0.01 | 2% | -$28.55 | 1,054 | 137 | 116 | 2 | 3 | 124 min |
| 48 | NinjaBot TS4 | loses money | **-13.47** | -13.98 | -12.95 |  | -$12,082 | -$92,774 | $92,774 | -0.13 | 0.01 | 4% | -$25.54 | 3,632 | 473 | 385 | 8 | 1 | 1 min |
| 49 | ATS Strategy 292 (published rules) | loses money | **-14.56** | -13.37 | -15.75 |  | -$15,489 | -$118,933 | $118,933 | -0.13 | 0.14 | 10% | -$29.17 | 4,077 | 531 | 92 | 5 | 3 | 1 min |
| 50 | OrderFlox VBreak2 | loses money | **-16.18** | -15.56 | -16.81 |  | -$33,376 | -$256,279 | $256,288 | -0.13 | 0.26 | 58% | -$24.37 | 10,517 | 1,370 | 15 | 37 | 0 | 1 min |
| 51 | ATS Strategy 3 Enhanced Optimized | loses money | **-16.44** | -16.42 | -16.46 |  | -$10,549 | -$80,998 | $81,060 | -0.13 | 0.17 | 29% | -$29.33 | 2,762 | 360 | 19 | 16 | 0 | 135 min |

Not ranked: ATS Strategy 120a Enhanced Optimized (no setting trades at least 20 times a year). OrderFlox MORB V1 Overnight Optimized (lost money in the first search, no valid accurate run: the strategy's scheduled exit did not fill in time (missing one-minute bars), so the accurate run does not count). OrderFlox VORB and OrderFlox VORB Optimized (needs 120 earlier days with every one-minute bar of its trading window; the data has only 6).

## NQ

E-mini Nasdaq-100. Capital for one contract: $139,226 (three times the initial margin of 8 December). 55 strategies ranked, 39 passed.

| # | Strategy | Result | Score | Sharpe, all years | Sharpe since 2024 | Test over time, 2021 to 2024 | January choice, 2021 to 2026 | Net a year | Net, all years | Largest drawdown | Calmar | Profit factor | Winners | Average trade | Trades | Trades a year | Longest losing streak | Minutes held, average | Size limit, one order | Bars |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | [OrderFlox VORB][OpenVORB-NQ] **(basket)** *(one setting)* | **passed** | **2.39** | 2.39 | 2.39 | 2.96 |  | $72,190 | $563,771 | $22,901 | 3.15 | 1.47 | 46% | $323.82 | 1,741 | 223 | 9 | 190 | 3 | 1 min |
| 2 | [OrderFlox VORB Optimized][OpenVORBOptimized-NQ] *(one setting)* | **passed** | **2.35** | 2.25 | 2.44 | 2.73 | 2.16 | $65,696 | $513,051 | $19,413 | 3.38 | 1.50 | 39% | $294.69 | 1,741 | 223 | 9 | 165 | 3 | 1 min |
| 3 | [OrderFlox PressureFlow][OpenPressureFlow-NQ] | **passed**, size limit 0 | **2.19** | 1.82 | 2.55 | 1.46 | 1.49 | $38,970 | $304,339 | $15,633 | 2.49 | 1.89 | 56% | $602.65 | 505 | 65 | 6 | 261 | 0 | 1 min |
| 4 | [NinjaBot Momentum Optimized][OpenMomentumOptimized-NQ] *(one setting)* | **passed** | **2.14** | 1.21 | 3.07 | 0.25 | 1.31 | $12,072 | $94,273 | $37,844 | 0.32 | 1.40 | 54% | $151.32 | 623 | 80 | 7 | 25 | 2 | 15 min |
| 5 | [OrderFlox VBreak2 Optimized][OpenVBreak2Optimized-NQ] *(one setting)* | **passed** | **2.12** | 2.21 | 2.04 | 2.48 | 2.06 | $38,312 | $299,198 | $10,549 | 3.63 | 1.38 | 64% | $111.02 | 2,695 | 345 | 10 | 57 | 3 | 1 min |
| 6 | [OrderFlox VBreak2][OpenVBreak2-NQ] | **passed** | **2.12** | 2.00 | 2.23 | 1.38 | 1.44 | $32,443 | $253,366 | $13,629 | 2.38 | 1.43 | 63% | $170.04 | 1,490 | 191 | 10 | 95 | 3 | 1 min |
| 7 | [OrderFlox PressureFlow Optimized][OpenPressureFlowOptimized-NQ] *(one setting)* | **passed** | **2.04** | 1.78 | 2.31 | 1.95 | 1.15 | $28,632 | $223,602 | $13,227 | 2.16 | 1.86 | 51% | $429.18 | 521 | 67 | 8 | 142 | 3 | 1 min |
| 8 | [NinjaBot Momentum][OpenMomentum-NQ] *(one setting)* | **passed** | **1.90** | 0.86 | 2.95 | 0.46 |  | $11,407 | $89,081 | $46,393 | 0.25 | 1.18 | 52% | $83.64 | 1,065 | 136 | 10 | 46 | 1 | 15 min |
| 9 | [OrderFlox MORB V1 Optimized][OpenMORBV1Optimized-NQ] *(one setting)* | **passed**, size limit 0 | **1.68** | 1.05 | 2.32 | 0.16 | 0.99 | $22,155 | $173,018 | $46,814 | 0.47 | 1.14 | 39% | $47.74 | 3,624 | 464 | 23 | 88 | 0 | 1 min |
| 10 | [OrderFlox MORB V1][OpenMORBV1-NQ] | **passed**, size limit 0 | **1.68** | 1.01 | 2.34 | 0.13 | 1.22 | $19,330 | $150,955 | $56,009 | 0.35 | 1.14 | 39% | $41.40 | 3,646 | 467 | 17 | 76 | 0 | 1 min |
| 11 | [OrderFlox VBreak1 Optimized][OpenVBreak1Optimized-NQ] *(one setting)* | **passed** | **1.65** | 1.70 | 1.60 | 1.89 | 1.52 | $33,564 | $262,117 | $21,854 | 1.54 | 1.48 | 42% | $256.22 | 1,023 | 131 | 8 | 141 | 3 | 1 min |
| 12 | [OrderFlox VBreak1][OpenVBreak1-NQ] | **passed** | **1.55** | 1.59 | 1.51 | 1.69 | 1.25 | $35,011 | $273,418 | $21,324 | 1.64 | 1.50 | 44% | $279.00 | 980 | 125 | 9 | 149 | 3 | 1 min |
| 13 | [OrderFlox MORB V1 Overnight Optimized][OpenMORBV1OvernightOptimized-NQ] *(one setting)* | **passed** | **1.54** | 1.26 | 1.81 | 1.19 |  | $33,209 | $259,349 | $20,217 | 1.64 | 1.30 | 36% | $180.73 | 1,435 | 184 | 16 | 166 | 1 | 2 min |
| 14 | [NinjaBot Trend][OpenTrend-NQ] | **passed** | **1.46** | 0.95 | 1.98 | 0.57 | 0.67 | $13,920 | $108,709 | $20,899 | 0.67 | 1.18 | 62% | $71.99 | 1,510 | 193 | 6 | 55 | 3 | 15 min |
| 15 | [ATS Strategy 115 Optimized][Strategy115Optimized-NQ] *(one setting)* | **passed** | **1.36** | 1.05 | 1.66 | 0.90 |  | $40,170 | $313,708 | $36,532 | 1.10 | 1.18 | 49% | $116.40 | 2,695 | 345 | 11 | 131 | 4 | 60 min |
| 16 | [NinjaBot Range Optimized][OpenRangeOptimized-NQ] *(one setting)* | **passed**, size limit 0 | **1.27** | 0.94 | 1.59 | 0.85 |  | $35,157 | $274,556 | $39,995 | 0.88 | 1.09 | 58% | $42.77 | 6,419 | 822 | 8 | 111 | 0 | 5 min |
| 17 | [NinjaBot Impulse Optimized][OpenImpulseOptimized-NQ] *(one setting)* | **passed**, size limit 0 | **1.22** | 1.00 | 1.43 | 1.00 |  | $38,511 | $300,754 | $43,045 | 0.89 | 1.25 | 40% | $253.16 | 1,188 | 152 | 12 | 363 | 0 | 5 min |
| 18 | [ATS Strategy 159 Optimized][Strategy159Optimized-NQ] *(one setting)* | **passed** | **1.20** | 0.82 | 1.57 | 1.05 |  | $16,335 | $127,569 | $31,410 | 0.52 | 1.25 | 54% | $82.62 | 1,544 | 198 | 10 | 61 | 3 | 8 min |
| 19 | [NinjaBot Trend Optimized][OpenTrendOptimized-NQ] *(one setting)* | **passed** | **1.17** | 0.86 | 1.48 | 0.88 |  | $18,938 | $147,898 | $29,731 | 0.64 | 1.19 | 50% | $107.72 | 1,373 | 176 | 8 | 58 | 2 | 15 min |
| 20 | [ATS Strategy 1 Enhanced Optimized][Strategy1EnhancedOptimized-NQ] *(one setting)* | **passed**, size limit 0 | **1.14** | 0.76 | 1.53 | 0.64 |  | $16,192 | $126,455 | $24,169 | 0.67 | 1.21 | 35% | $114.54 | 1,104 | 141 | 16 | 211 | 0 | 28 min |
| 21 | [NinjaBot TS4][OpenTS4-NQ] *(one setting)* | **passed** | **1.10** | 0.71 | 1.48 | 0.65 |  | $6,578 | $51,374 | $15,174 | 0.43 | 1.10 | 82% | $17.27 | 2,974 | 381 | 5 | 20 | 1 | 1 min |
| 22 | [NinjaBot TS4 Optimized Hold-Limited][OpenTS4OptimizedHoldLimited-NQ] *(one setting)* | **passed**, size limit 0 | **0.99** | 0.73 | 1.24 | 0.56 |  | $8,917 | $69,635 | $29,685 | 0.30 | 1.21 | 91% | $38.24 | 1,821 | 233 | 3 | 33 | 0 | 1 min |
| 23 | [NinjaBot Volatility Optimized][OpenVolatilityOptimized-NQ] *(one setting)* | **passed** | **0.96** | 0.80 | 1.12 | 1.16 |  | $25,338 | $197,877 | $38,629 | 0.66 | 1.13 | 44% | $78.59 | 2,518 | 322 | 11 | 89 | 4 | 5 min |
| 24 | [ATS Strategy 210A Optimized][Strategy210AOptimized-NQ] *(one setting)* | **passed**, size limit 0 | **0.95** | 0.86 | 1.03 | 0.84 |  | $28,931 | $225,936 | $46,587 | 0.62 | 1.20 | 47% | $124.69 | 1,812 | 232 | 12 | 181 | 0 | 60 min |
| 25 | [ATS Strategy 210B Optimized][Strategy210BOptimized-NQ] *(one setting)* | **passed**, size limit 0 | **0.90** | 0.80 | 0.99 | 1.08 |  | $34,508 | $269,493 | $55,725 | 0.62 | 1.15 | 45% | $110.27 | 2,444 | 313 | 11 | 225 | 0 | 60 min |
| 26 | [ATS Strategy 131 Optimized][Strategy131Optimized-NQ] *(one setting)* | **passed**, size limit 0 | **0.87** | 0.65 | 1.09 | 0.80 |  | $8,032 | $62,724 | $30,680 | 0.26 | 1.13 | 49% | $35.00 | 1,792 | 229 | 15 | 28 | 0 | 16 min |
| 27 | [NinjaBot TS4 Optimized][OpenTS4Optimized-NQ] *(one setting)* | **passed**, size limit 0 | **0.86** | 0.72 | 1.00 | 0.67 |  | $12,340 | $96,368 | $34,030 | 0.36 | 1.13 | 77% | $53.57 | 1,799 | 230 | 5 | 58 | 0 | 1 min |
| 28 | [OrderFlox MORB V2 Overnight Optimized][OpenMORBV2OvernightOptimized-NQ] *(one setting)* | **passed** | **0.84** | 0.64 | 1.03 | 0.64 |  | $17,594 | $137,397 | $34,874 | 0.50 | 1.15 | 50% | $114.50 | 1,200 | 154 | 9 | 231 | 1 | 1 min |
| 29 | [ATS Strategy 120a Optimized][Strategy120aOptimized-NQ] *(one setting)* | **passed**, size limit 0 | **0.81** | 0.65 | 0.97 | 0.27 |  | $33,111 | $258,585 | $96,526 | 0.34 | 1.10 | 57% | $109.71 | 2,357 | 302 | 11 | 438 | 0 | 60 min |
| 30 | [ATS Strategy 130 Optimized][Strategy130Optimized-NQ] *(one setting)* | **passed**, size limit 0 | **0.79** | 0.58 | 1.00 | 0.64 |  | $2,240 | $17,497 | $6,076 | 0.37 | 1.31 | 47% | $86.62 | 202 | 26 | 7 | 69 | 0 | 7 min |
| 31 | [ATS Strategy 134 Optimized][Strategy134Optimized-NQ] *(one setting)* | **passed** | **0.77** | 0.57 | 0.97 | 0.51 |  | $10,188 | $79,561 | $22,340 | 0.46 | 1.19 | 43% | $97.86 | 813 | 104 | 9 | 62 | 6 | 21 min |
| 32 | [ATS Strategy 4 Enhanced Optimized][Strategy4EnhancedOptimized-NQ] *(one setting)* | **passed**, size limit 0 | **0.75** | 0.55 | 0.94 | 0.27 |  | $14,133 | $110,376 | $45,446 | 0.31 | 1.24 | 47% | $283.74 | 389 | 50 | 7 | 575 | 0 | 55 min |
| 33 | [ATS Strategy 3 Enhanced (July) Optimized][Strategy3EnhJulyOptimized-NQ] *(one setting)* | **passed**, size limit 0 | **0.61** | 0.55 | 0.66 | 0.92 |  | $27,653 | $215,954 | $99,332 | 0.28 | 1.09 | 44% | $81.43 | 2,652 | 340 | 12 | 284 | 0 | 47 min |
| 34 | [NinjaBot Volatility Optimized Hold-Limited][OpenVolatilityOptimizedHoldLimited-NQ] *(one setting)* | **passed** | **0.59** | 0.19 | 1.00 | 0.17 |  | $5,754 | $44,935 | $92,235 | 0.06 | 1.02 | 75% | $7.07 | 6,354 | 814 | 8 | 23 | 4 | 5 min |
| 35 | [ATS Strategy 120a Enhanced Optimized][Strategy120aEnhOptimized-NQ] *(one setting)* | **passed**, size limit 0 | **0.44** | 0.31 | 0.56 | 0.08 |  | $14,307 | $111,731 | $96,334 | 0.15 | 1.05 | 57% | $57.01 | 1,960 | 251 | 7 | 298 | 0 | 60 min |
| 36 | [ATS Strategy 2 Enhanced Optimized][Strategy2EnhancedOptimized-NQ] *(one setting)* | **passed**, size limit 0 | **0.31** | 0.54 | 0.08 | 0.62 |  | $2,616 | $20,433 | $8,423 | 0.31 | 1.19 | 77% | $46.02 | 444 | 57 | 4 | 62 | 0 | 75 min |
| 37 | [ATS Strategy 4455 Optimized][Strategy4455Optimized-NQ] *(one setting)* | **passed**, size limit 0 | **0.25** | 0.07 | 0.44 | 0.15 |  | $641 | $5,009 | $21,842 | 0.03 | 1.06 | 78% | $19.64 | 255 | 33 | 3 | 355 | 0 | 22 min |
| 38 | [ATS Strategy 112 Optimized][Strategy112Optimized-NQ] *(one setting)* | **passed**, size limit 0 | **0.23** | 0.18 | 0.28 | 0.39 |  | $1,374 | $10,730 | $12,064 | 0.11 | 1.06 | 17% | $21.59 | 497 | 64 | 22 | 64 | 0 | 8 min |
| 39 | [ATS Strategy 184 (published rules)][Strategy184PortfolioMomentum8-NQ] | **passed**, size limit 0 | **0.14** | 0.16 | 0.13 | 0.44 |  | $3,722 | $29,064 | $56,895 | 0.07 | 1.05 | 51% | $38.50 | 755 | 97 | 10 | 229 | 0 | 60 min |
| 40 | OrderFlox MORB V2 | failed the test over time | **1.40** | 0.88 | 1.93 | -0.34 | 0.30 | $17,860 | $139,480 | $36,465 | 0.49 | 1.12 | 36% | $38.30 | 3,642 | 466 | 23 | 84 | 0 | 1 min |
| 41 | OrderFlox MORB V2 Optimized *(one setting)* | failed the test over time | **1.06** | 0.55 | 1.57 | -0.06 |  | $16,929 | $132,211 | $88,344 | 0.19 | 1.08 | 27% | $37.86 | 3,492 | 447 | 27 | 168 | 0 | 1 min |
| 42 | ATS Strategy 287 (published rules) | failed the test over time | **0.82** | 0.54 | 1.09 | -0.01 |  | $26,242 | $204,940 | $80,544 | 0.33 | 1.13 | 44% | $112.36 | 1,824 | 234 | 10 | 382 | 0 | 60 min |
| 43 | ATS Strategy 3 Enhanced Optimized *(one setting)* | failed the test over time | **0.68** | 0.26 | 1.09 | -0.16 |  | $3,699 | $28,889 | $52,834 | 0.07 | 1.03 | 45% | $8.59 | 3,364 | 431 | 10 | 85 | 0 | 135 min |
| 44 | ATS Strategy 120c Optimized *(one setting)* *(standard fills)* | loses money | **0.48** | -0.09 | 1.04 | -0.74 |  | -$3,887 | -$30,355 | $236,992 | -0.02 | 0.99 | 50% | -$12.89 | 2,355 | 302 | 13 | 273 | 0 | 100 min |
| 45 | ATS Strategy 223 (published rules) | failed the test over time | **0.44** | 0.32 | 0.55 | -0.11 |  | $2,934 | $22,916 | $20,842 | 0.14 | 1.22 | 49% | $59.21 | 387 | 50 | 10 | 48 | 0 | 1 min |
| 46 | ATS Strategy 120b Optimized *(one setting)* *(standard fills)* | failed the test over time | **0.36** | 0.13 | 0.59 | -0.08 |  | $3,880 | $30,305 | $79,550 | 0.05 | 1.03 | 56% | $24.92 | 1,216 | 156 | 6 | 278 | 0 | 80 min |
| 47 | ATS Strategy 5 Enhanced Optimized *(one setting)* | failed the test over time | **0.31** | 0.10 | 0.51 | -0.46 |  | $2,255 | $17,608 | $55,671 | 0.04 | 1.03 | 23% | $16.23 | 1,085 | 139 | 32 | 172 | 0 | 22 min |
| 48 | NinjaBot Impulse *(one setting)* | loses money | **0.27** | -0.03 | 0.57 | -0.05 |  | -$229 | -$1,785 | $27,679 | -0.01 | 1.00 | 80% | -$0.78 | 2,285 | 293 | 4 | 38 | 0 | 5 min |
| 49 | NinjaBot Range | loses money | **0.23** | -0.16 | 0.63 |  |  | -$2,274 | -$17,759 | $76,177 | -0.03 | 0.98 | 50% | -$6.24 | 2,847 | 365 | 10 | 68 | 0 | 5 min |
| 50 | ATS Strategy 185 (published rules) | failed the test over time | **0.23** | 0.18 | 0.28 | -0.69 |  | $5,681 | $44,368 | $52,740 | 0.11 | 1.08 | 48% | $93.02 | 477 | 61 | 9 | 550 | 0 | 60 min |
| 51 | NinjaBot Volatility | loses money | **0.22** | -0.17 | 0.61 |  | -0.30 | -$3,434 | -$26,819 | $102,627 | -0.03 | 0.98 | 65% | -$6.32 | 4,246 | 544 | 11 | 13 | 9 | 5 min |
| 52 | ATS Strategy 182 (published rules) | loses money | **-0.12** | -0.13 | -0.10 |  |  | -$3,494 | -$27,283 | $74,401 | -0.05 | 0.96 | 50% | -$22.70 | 1,202 | 154 | 12 | 156 | 0 | 60 min |
| 53 | ATS Strategy 101v2 Optimized | loses money | **-0.39** | -0.26 | -0.52 |  |  | -$733 | -$5,726 | $13,256 | -0.06 | 0.93 | 26% | -$11.32 | 506 | 65 | 17 | 12 | 1 | 90 min |
| 54 | ATS Strategy 292 (published rules) | loses money | **-1.22** | -1.44 | -1.00 |  |  | -$19,639 | -$153,368 | $166,832 | -0.12 | 0.89 | 34% | -$13.69 | 11,203 | 1,435 | 23 | 5 | 0 | 1 min |
| 55 | ATS Strategy 133 Optimized *(one setting)* | loses money | **-1.31** | -1.35 | -1.26 | -0.92 | 4.69 | -$2,295 | -$17,927 | $19,556 | -0.12 | 0.74 | 10% | -$12.77 | 1,404 | 180 | 37 | 2 | 0 | 124 min |

## UB

Ultra T-Bond. Capital for one contract: $16,995 (three times the initial margin of 8 December). 46 strategies ranked, none passed.

| # | Strategy | Result | Score | Sharpe, all years | Sharpe since 2024 | Test over time, 2021 to 2024 | Net a year | Net, all years | Largest drawdown | Calmar | Profit factor | Winners | Average trade | Trades | Trades a year | Longest losing streak | Minutes held, average | Size limit, one order | Bars |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | [ATS Strategy 223 (published rules)][Strategy223WednesdayShort-UB] | loses money | **-0.31** | -0.32 | -0.30 |  | -$1,264 | -$9,830 | $18,380 | -0.07 | 0.86 | 38% | -$25.14 | 391 | 50 | 11 | 90 | 1 | 1 min |
| 2 | OrderFlox PressureFlow | loses money | **-0.35** | -0.02 | -0.69 | -1.22 | -$59 | -$459 | $19,248 | 0.00 | 0.99 | 48% | -$1.87 | 246 | 32 | 7 | 171 | 0 | 1 min |
| 3 | ATS Strategy 101v2 Optimized | loses money | **-0.41** | -0.45 | -0.38 | -0.23 | -$2,085 | -$16,218 | $17,359 | -0.12 | 0.77 | 44% | -$82.33 | 197 | 25 | 10 | 375 | 1 | 90 min |
| 4 | ATS Strategy 4 Enhanced Optimized | loses money | **-0.49** | -0.46 | -0.52 | -1.00 | -$3,467 | -$26,967 | $44,277 | -0.08 | 0.83 | 39% | -$72.49 | 372 | 48 | 9 | 575 | 0 | 55 min |
| 5 | ATS Strategy 4455 Optimized | loses money | **-0.57** | -0.55 | -0.59 |  | -$890 | -$6,919 | $7,472 | -0.12 | 0.42 | 94% | -$40.46 | 171 | 22 | 1 | 205 | 0 | 22 min |
| 6 | ATS Strategy 134 Optimized | loses money | **-0.59** | -0.47 | -0.70 |  | -$4,195 | -$32,625 | $47,531 | -0.09 | 0.86 | 36% | -$51.95 | 628 | 81 | 12 | 414 | 0 | 21 min |
| 7 | ATS Strategy 5 Enhanced Optimized | loses money | **-0.71** | -1.02 | -0.39 |  | -$9,676 | -$75,257 | $79,491 | -0.12 | 0.78 | 30% | -$66.84 | 1,126 | 145 | 31 | 249 | 0 | 22 min |
| 8 | OrderFlox PressureFlow Optimized | loses money | **-0.85** | -0.66 | -1.04 |  | -$2,739 | -$21,306 | $27,345 | -0.10 | 0.80 | 36% | -$50.49 | 422 | 54 | 9 | 135 | 0 | 1 min |
| 9 | ATS Strategy 159 Optimized | loses money | **-0.88** | -0.70 | -1.07 |  | -$4,842 | -$37,664 | $47,524 | -0.10 | 0.73 | 30% | -$53.05 | 710 | 91 | 26 | 150 | 0 | 8 min |
| 10 | ATS Strategy 120a Enhanced Optimized | loses money | **-0.91** | -0.64 | -1.18 |  | -$9,869 | -$76,755 | $110,482 | -0.09 | 0.89 | 57% | -$39.20 | 1,958 | 252 | 7 | 281 | 0 | 60 min |
| 11 | ATS Strategy 185 (published rules) | loses money | **-1.01** | -0.75 | -1.27 |  | -$3,813 | -$29,653 | $38,138 | -0.10 | 0.74 | 43% | -$65.60 | 452 | 58 | 7 | 496 | 0 | 60 min |
| 12 | NinjaBot Momentum Optimized | loses money | **-1.08** | -0.98 | -1.17 |  | -$4,509 | -$35,073 | $36,676 | -0.12 | 0.78 | 44% | -$45.61 | 769 | 99 | 12 | 44 | 2 | 15 min |
| 13 | NinjaBot Impulse Optimized | loses money | **-1.15** | -0.33 | -1.97 |  | -$4,214 | -$32,775 | $57,435 | -0.07 | 0.93 | 39% | -$27.92 | 1,174 | 151 | 10 | 423 | 0 | 5 min |
| 14 | OrderFlox VBreak1 | loses money | **-1.20** | -0.83 | -1.57 |  | -$5,181 | -$40,294 | $45,520 | -0.11 | 0.81 | 45% | -$53.37 | 755 | 97 | 11 | 171 | 1 | 1 min |
| 15 | OrderFlox VBreak1 Optimized | loses money | **-1.23** | -1.35 | -1.12 |  | -$6,968 | -$54,198 | $55,127 | -0.13 | 0.73 | 37% | -$75.48 | 718 | 92 | 18 | 118 | 1 | 1 min |
| 16 | OrderFlox MORB V1 Overnight Optimized | loses money | **-1.23** | -1.42 | -1.04 |  | -$5,984 | -$46,542 | $48,831 | -0.12 | 0.65 | 24% | -$81.37 | 572 | 74 | 25 | 101 | 0 | 2 min |
| 17 | ATS Strategy 120a Optimized | loses money | **-1.27** | -1.26 | -1.27 |  | -$25,289 | -$196,693 | $210,065 | -0.12 | 0.82 | 48% | -$83.88 | 2,345 | 302 | 9 | 557 | 0 | 60 min |
| 18 | ATS Strategy 115 Optimized | loses money | **-1.49** | -1.00 | -1.97 |  | -$18,418 | -$143,253 | $166,561 | -0.11 | 0.85 | 42% | -$57.19 | 2,505 | 322 | 12 | 368 | 0 | 60 min |
| 19 | ATS Strategy 2 Enhanced Optimized | loses money | **-1.51** | -1.70 | -1.32 |  | -$2,693 | -$20,949 | $20,949 | -0.13 | 0.55 | 47% | -$69.37 | 302 | 39 | 7 | 53 | 0 | 75 min |
| 20 | NinjaBot Trend Optimized | loses money | **-1.57** | -1.52 | -1.63 |  | -$8,599 | -$66,881 | $67,798 | -0.13 | 0.70 | 42% | -$67.76 | 987 | 127 | 14 | 54 | 2 | 15 min |
| 21 | ATS Strategy 287 (published rules) | loses money | **-1.69** | -1.31 | -2.07 |  | -$10,872 | -$84,562 | $86,805 | -0.13 | 0.77 | 37% | -$44.72 | 1,891 | 243 | 16 | 343 | 0 | 60 min |
| 22 | OrderFlox MORB V2 Overnight Optimized | loses money | **-1.71** | -1.25 | -2.16 |  | -$6,969 | -$54,200 | $63,086 | -0.11 | 0.75 | 32% | -$63.77 | 850 | 109 | 15 | 135 | 0 | 1 min |
| 23 | ATS Strategy 210B Optimized | loses money | **-1.82** | -1.12 | -2.53 |  | -$13,416 | -$104,349 | $111,448 | -0.12 | 0.79 | 39% | -$58.30 | 1,790 | 230 | 14 | 248 | 0 | 60 min |
| 24 | ATS Strategy 184 (published rules) | loses money | **-2.00** | -1.57 | -2.43 |  | -$7,475 | -$58,136 | $58,533 | -0.13 | 0.55 | 34% | -$90.13 | 645 | 83 | 12 | 226 | 0 | 60 min |
| 25 | ATS Strategy 210A Optimized | loses money | **-2.05** | -1.31 | -2.79 |  | -$15,716 | -$122,239 | $129,210 | -0.12 | 0.77 | 39% | -$63.50 | 1,925 | 248 | 14 | 227 | 0 | 60 min |
| 26 | OrderFlox VORB | loses money | **-2.07** | -1.63 | -2.50 |  | -$12,441 | -$96,765 | $98,569 | -0.13 | 0.70 | 33% | -$89.27 | 1,084 | 139 | 16 | 130 | 0 | 1 min |
| 27 | ATS Strategy 112 Optimized | loses money | **-2.40** | -2.20 | -2.60 |  | -$1,383 | -$10,758 | $10,866 | -0.13 | 0.29 | 7% | -$54.06 | 199 | 26 | 42 | 4 | 0 | 8 min |
| 28 | OrderFlox VORB Optimized | loses money | **-2.46** | -2.00 | -2.92 |  | -$9,875 | -$76,809 | $80,989 | -0.12 | 0.62 | 22% | -$70.66 | 1,087 | 140 | 23 | 57 | 1 | 1 min |
| 29 | NinjaBot Volatility Optimized | loses money | **-2.58** | -1.94 | -3.21 |  | -$19,243 | -$149,667 | $150,936 | -0.13 | 0.72 | 32% | -$77.55 | 1,930 | 248 | 13 | 105 | 1 | 5 min |
| 30 | ATS Strategy 130 Optimized | loses money | **-2.65** | -2.39 | -2.91 |  | -$1,632 | -$12,694 | $12,694 | -0.13 | 0.30 | 23% | -$61.62 | 206 | 26 | 11 | 10 | 1 | 7 min |
| 31 | NinjaBot Momentum | loses money | **-2.90** | -3.15 | -2.65 |  | -$8,170 | -$63,542 | $64,833 | -0.13 | 0.54 | 44% | -$66.26 | 959 | 123 | 16 | 17 | 1 | 15 min |
| 32 | NinjaBot Volatility Optimized Hold-Limited | loses money | **-3.24** | -2.65 | -3.82 |  | -$19,438 | -$151,187 | $151,540 | -0.13 | 0.62 | 57% | -$77.85 | 1,942 | 250 | 8 | 32 | 2 | 5 min |
| 33 | NinjaBot Volatility | loses money | **-3.27** | -2.79 | -3.76 |  | -$18,477 | -$143,712 | $143,891 | -0.13 | 0.60 | 51% | -$78.49 | 1,831 | 235 | 10 | 27 | 2 | 5 min |
| 34 | NinjaBot Range Optimized | loses money | **-3.31** | -3.01 | -3.61 |  | -$16,855 | -$131,091 | $131,390 | -0.13 | 0.64 | 60% | -$59.67 | 2,197 | 282 | 8 | 114 | 0 | 5 min |
| 35 | ATS Strategy 182 (published rules) | loses money | **-3.33** | -2.71 | -3.95 |  | -$11,258 | -$87,559 | $89,473 | -0.13 | 0.47 | 33% | -$80.55 | 1,087 | 140 | 15 | 123 | 0 | 60 min |
| 36 | OrderFlox VBreak2 Optimized | loses money | **-3.74** | -4.14 | -3.33 |  | -$9,372 | -$72,890 | $73,347 | -0.13 | 0.39 | 41% | -$65.90 | 1,106 | 142 | 12 | 15 | 1 | 1 min |
| 37 | NinjaBot Trend | loses money | **-4.66** | -4.19 | -5.14 |  | -$11,490 | -$89,366 | $89,412 | -0.13 | 0.52 | 36% | -$57.54 | 1,553 | 200 | 19 | 14 | 1 | 15 min |
| 38 | ATS Strategy 131 Optimized | loses money | **-4.96** | -4.40 | -5.51 |  | -$10,718 | -$83,359 | $83,359 | -0.13 | 0.40 | 27% | -$69.41 | 1,201 | 154 | 22 | 15 | 0 | 16 min |
| 39 | OrderFlox VBreak2 | loses money | **-5.17** | -5.76 | -4.57 |  | -$19,981 | -$155,409 | $156,265 | -0.13 | 0.42 | 57% | -$65.88 | 2,359 | 303 | 10 | 21 | 0 | 1 min |
| 40 | OrderFlox MORB V2 Optimized | loses money | **-5.37** | -4.50 | -6.23 |  | -$16,682 | -$129,751 | $130,230 | -0.13 | 0.40 | 8% | -$66.30 | 1,957 | 252 | 67 | 40 | 0 | 1 min |
| 41 | OrderFlox MORB V2 | loses money | **-6.97** | -5.74 | -8.21 |  | -$17,042 | -$132,551 | $133,073 | -0.13 | 0.30 | 6% | -$67.84 | 1,954 | 251 | 67 | 24 | 0 | 1 min |
| 42 | NinjaBot Impulse | loses money | **-9.08** | -9.34 | -8.82 |  | -$21,152 | -$164,519 | $164,519 | -0.13 | 0.03 | 6% | -$61.30 | 2,684 | 345 | 124 | 8 | 0 | 5 min |
| 43 | OrderFlox MORB V1 | loses money | **-13.03** | -10.28 | -15.78 |  | -$17,727 | -$137,876 | $137,876 | -0.13 | 0.12 | 3% | -$70.45 | 1,957 | 252 | 146 | 12 | 0 | 1 min |
| 44 | OrderFlox MORB V1 Optimized | loses money | **-13.03** | -10.26 | -15.81 |  | -$17,703 | -$137,688 | $137,688 | -0.13 | 0.12 | 3% | -$70.36 | 1,957 | 252 | 146 | 12 | 0 | 1 min |
| 45 | ATS Strategy 292 (published rules) | loses money | **-14.56** | -14.16 | -14.96 |  | -$54,546 | -$424,244 | $424,244 | -0.13 | 0.29 | 16% | -$70.53 | 6,015 | 773 | 71 | 5 | 0 | 1 min |
| 46 | ATS Strategy 133 Optimized | loses money | **-14.75** | -14.40 | -15.11 |  | -$11,101 | -$86,338 | $86,338 | -0.13 | 0.01 | 2% | -$72.19 | 1,196 | 154 | 226 | 1 | 0 | 124 min |

Not ranked: ATS Strategy 1 Enhanced Optimized, ATS Strategy 120b Optimized, ATS Strategy 120c Optimized, ATS Strategy 3 Enhanced (July) Optimized, NinjaBot TS4, NinjaBot TS4 Optimized and NinjaBot TS4 Optimized Hold-Limited (no setting trades at least 20 times a year). ATS Strategy 3 Enhanced Optimized (lost money in the first search, no valid accurate run: two trades closed on 9 February 2026, a day that is missing in the study's minute bars of UB, so the accurate run does not count). NinjaBot Range (lost money in the first search, no valid accurate run: the strategy's scheduled exit did not fill in time (missing one-minute bars), so the accurate run does not count).

## FGBS

Euro-Schatz. Capital for one contract: $1,390 (three times the initial margin of 8 December). 50 strategies ranked, none passed.

| # | Strategy | Result | Score | Sharpe, all years | Sharpe since 2024 | Test over time, 2021 to 2024 | Net a year | Net, all years | Largest drawdown | Calmar | Profit factor | Winners | Average trade | Trades | Trades a year | Longest losing streak | Minutes held, average | Size limit, one order | Bars |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | [ATS Strategy 101v2 Optimized][Strategy101v2Optimized-FGBS] | loses money | **-0.10** | -0.17 | -0.03 |  | -$104 | -$797 | $2,044 | -0.05 | 0.93 | 45% | -$2.46 | 324 | 42 | 7 | 715 | 0 | 90 min |
| 2 | ATS Strategy 1 Enhanced Optimized | loses money | **-0.85** | -0.77 | -0.94 |  | -$480 | -$3,685 | $3,933 | -0.12 | 0.71 | 31% | -$8.81 | 418 | 54 | 15 | 415 | 0 | 28 min |
| 3 | ATS Strategy 185 (published rules) | loses money | **-0.87** | -0.67 | -1.06 |  | -$280 | -$2,150 | $3,196 | -0.09 | 0.70 | 38% | -$9.19 | 234 | 30 | 10 | 503 | 0 | 60 min |
| 4 | OrderFlox PressureFlow | loses money | **-0.90** | -1.28 | -0.51 | -2.15 | -$424 | -$3,256 | $3,504 | -0.12 | 0.46 | 26% | -$20.48 | 159 | 21 | 12 | 362 | 0 | 1 min |
| 5 | NinjaBot Impulse Optimized | loses money | **-1.26** | -0.88 | -1.65 |  | -$601 | -$4,617 | $4,722 | -0.13 | 0.70 | 38% | -$11.87 | 389 | 51 | 13 | 707 | 0 | 5 min |
| 6 | ATS Strategy 210B Optimized | loses money | **-1.29** | -1.11 | -1.46 |  | -$1,076 | -$8,266 | $8,769 | -0.12 | 0.72 | 34% | -$8.73 | 947 | 123 | 32 | 374 | 0 | 60 min |
| 7 | ATS Strategy 210A Optimized | loses money | **-1.34** | -1.11 | -1.57 |  | -$1,141 | -$8,758 | $8,974 | -0.13 | 0.72 | 34% | -$9.08 | 965 | 126 | 37 | 360 | 0 | 60 min |
| 8 | ATS Strategy 5 Enhanced Optimized | loses money | **-1.61** | -1.63 | -1.59 |  | -$704 | -$5,407 | $5,571 | -0.13 | 0.47 | 25% | -$15.81 | 342 | 45 | 18 | 293 | 0 | 22 min |
| 9 | ATS Strategy 134 Optimized | loses money | **-2.00** | -2.28 | -1.71 |  | -$1,185 | -$9,102 | $9,102 | -0.13 | 0.37 | 24% | -$22.09 | 412 | 54 | 16 | 471 | 0 | 21 min |
| 10 | ATS Strategy 120b Optimized *(standard fills)* | loses money | **-2.04** | -1.83 | -2.26 |  | -$1,833 | -$14,072 | $14,335 | -0.13 | 0.62 | 40% | -$14.72 | 956 | 125 | 18 | 585 | 0 | 80 min |
| 11 | ATS Strategy 4 Enhanced Optimized | loses money | **-2.22** | -2.40 | -2.04 |  | -$1,494 | -$11,474 | $11,576 | -0.13 | 0.40 | 24% | -$17.65 | 650 | 85 | 38 | 376 | 0 | 55 min |
| 12 | ATS Strategy 223 (published rules) | loses money | **-2.52** | -2.83 | -2.21 |  | -$699 | -$5,365 | $5,400 | -0.13 | 0.22 | 16% | -$13.86 | 387 | 50 | 47 | 92 | 0 | 1 min |
| 13 | ATS Strategy 3 Enhanced (July) Optimized | loses money | **-2.58** | -2.19 | -2.97 |  | -$3,836 | -$29,455 | $29,546 | -0.13 | 0.66 | 34% | -$12.14 | 2,427 | 316 | 23 | 630 | 0 | 47 min |
| 14 | ATS Strategy 4455 Optimized | loses money | **-2.62** | -2.47 | -2.77 |  | -$1,753 | -$13,464 | $13,523 | -0.13 | 0.26 | 23% | -$22.71 | 593 | 77 | 19 | 345 | 0 | 22 min |
| 15 | ATS Strategy 115 Optimized | loses money | **-2.65** | -2.43 | -2.88 |  | -$4,199 | -$32,246 | $32,701 | -0.13 | 0.63 | 34% | -$13.71 | 2,352 | 306 | 28 | 639 | 0 | 60 min |
| 16 | ATS Strategy 159 Optimized | loses money | **-2.69** | -2.52 | -2.87 |  | -$1,831 | -$14,056 | $14,079 | -0.13 | 0.41 | 23% | -$15.30 | 919 | 120 | 26 | 172 | 0 | 8 min |
| 17 | ATS Strategy 120c Optimized *(standard fills)* | loses money | **-2.75** | -2.32 | -3.18 |  | -$3,019 | -$23,181 | $23,181 | -0.13 | 0.63 | 37% | -$12.05 | 1,923 | 250 | 16 | 375 | 0 | 100 min |
| 18 | ATS Strategy 184 (published rules) | loses money | **-2.76** | -2.20 | -3.33 |  | -$833 | -$6,394 | $6,421 | -0.13 | 0.35 | 22% | -$17.05 | 375 | 49 | 16 | 246 | 0 | 60 min |
| 19 | OrderFlox PressureFlow Optimized | loses money | **-2.82** | -2.75 | -2.88 |  | -$1,057 | -$8,116 | $8,121 | -0.13 | 0.42 | 26% | -$16.77 | 484 | 63 | 29 | 160 | 0 | 1 min |
| 20 | ATS Strategy 2 Enhanced Optimized | loses money | **-3.00** | -2.93 | -3.06 |  | -$487 | -$3,737 | $3,737 | -0.13 | 0.28 | 38% | -$14.48 | 258 | 34 | 10 | 167 | 0 | 75 min |
| 21 | NinjaBot TS4 Optimized Hold-Limited | loses money | **-3.02** | -2.83 | -3.22 |  | -$1,519 | -$11,666 | $11,669 | -0.13 | 0.43 | 56% | -$12.01 | 971 | 126 | 39 | 187 | 0 | 1 min |
| 22 | ATS Strategy 120a Optimized | loses money | **-3.29** | -3.07 | -3.51 |  | -$3,882 | -$29,810 | $30,131 | -0.13 | 0.58 | 49% | -$15.41 | 1,935 | 252 | 10 | 484 | 0 | 60 min |
| 23 | OrderFlox VBreak1 Optimized | loses money | **-3.53** | -3.13 | -3.93 | -2.98 | -$1,762 | -$13,533 | $13,533 | -0.13 | 0.50 | 29% | -$15.79 | 857 | 112 | 26 | 280 | 0 | 1 min |
| 24 | NinjaBot Range Optimized | loses money | **-3.55** | -3.15 | -3.94 |  | -$1,429 | -$10,976 | $10,997 | -0.13 | 0.37 | 43% | -$17.65 | 622 | 81 | 12 | 96 | 0 | 5 min |
| 25 | OrderFlox VBreak1 | loses money | **-3.61** | -3.25 | -3.96 |  | -$2,634 | -$20,222 | $20,259 | -0.13 | 0.55 | 35% | -$15.80 | 1,280 | 167 | 17 | 403 | 0 | 1 min |
| 26 | ATS Strategy 287 (published rules) | loses money | **-3.62** | -2.92 | -4.31 |  | -$2,607 | -$20,016 | $20,048 | -0.13 | 0.51 | 30% | -$13.53 | 1,479 | 193 | 16 | 293 | 0 | 60 min |
| 27 | NinjaBot TS4 Optimized | loses money | **-3.74** | -3.51 | -3.96 |  | -$1,645 | -$12,628 | $12,628 | -0.13 | 0.39 | 51% | -$12.99 | 972 | 127 | 64 | 121 | 0 | 1 min |
| 28 | ATS Strategy 182 (published rules) | loses money | **-4.49** | -3.57 | -5.41 |  | -$1,640 | -$12,589 | $12,697 | -0.13 | 0.34 | 26% | -$15.68 | 803 | 105 | 20 | 158 | 0 | 60 min |
| 29 | NinjaBot Trend Optimized | loses money | **-4.90** | -4.42 | -5.38 |  | -$2,084 | -$16,001 | $16,021 | -0.13 | 0.29 | 22% | -$16.48 | 971 | 126 | 38 | 59 | 0 | 15 min |
| 30 | NinjaBot Momentum Optimized | loses money | **-4.95** | -4.71 | -5.18 |  | -$1,911 | -$14,676 | $14,734 | -0.13 | 0.28 | 22% | -$16.18 | 907 | 118 | 32 | 54 | 0 | 15 min |
| 31 | OrderFlox MORB V2 Optimized | loses money | **-5.05** | -5.12 | -4.99 | -4.26 | -$4,160 | -$31,945 | $31,945 | -0.13 | 0.47 | 24% | -$16.54 | 1,931 | 251 | 30 | 252 | 0 | 1 min |
| 32 | OrderFlox MORB V2 Overnight Optimized | loses money | **-5.14** | -5.33 | -4.95 | -5.14 | -$2,777 | -$21,322 | $21,322 | -0.13 | 0.34 | 23% | -$16.48 | 1,294 | 169 | 44 | 135 | 1 | 1 min |
| 33 | ATS Strategy 130 Optimized | loses money | **-5.31** | -5.31 | -5.31 |  | -$515 | -$3,952 | $3,952 | -0.13 | 0.01 | 1% | -$18.13 | 218 | 28 | 80 | 8 | 1 | 7 min |
| 34 | ATS Strategy 112 Optimized | loses money | **-5.43** | -5.76 | -5.10 |  | -$445 | -$3,417 | $3,417 | -0.13 | 0.00 | 0% | -$14.66 | 233 | 30 | 233 | 0 | 0 | 8 min |
| 35 | OrderFlox MORB V1 | loses money | **-5.69** | -5.97 | -5.41 |  | -$4,077 | -$31,308 | $31,310 | -0.13 | 0.43 | 21% | -$16.20 | 1,933 | 252 | 42 | 204 | 0 | 1 min |
| 36 | OrderFlox MORB V1 Optimized | loses money | **-5.69** | -5.97 | -5.41 |  | -$4,077 | -$31,308 | $31,310 | -0.13 | 0.43 | 21% | -$16.20 | 1,933 | 252 | 42 | 204 | 0 | 1 min |
| 37 | ATS Strategy 131 Optimized | loses money | **-6.06** | -5.49 | -6.63 |  | -$1,246 | -$9,571 | $9,571 | -0.13 | 0.13 | 13% | -$15.90 | 602 | 78 | 65 | 16 | 0 | 16 min |
| 38 | OrderFlox MORB V2 | loses money | **-6.15** | -6.68 | -5.61 |  | -$4,617 | -$35,452 | $35,473 | -0.13 | 0.38 | 19% | -$18.35 | 1,932 | 252 | 28 | 177 | 0 | 1 min |
| 39 | NinjaBot Volatility Optimized | loses money | **-6.20** | -5.71 | -6.69 |  | -$4,044 | -$31,056 | $31,056 | -0.13 | 0.35 | 22% | -$16.15 | 1,923 | 250 | 55 | 101 | 0 | 5 min |
| 40 | ATS Strategy 292 (published rules) | loses money | **-7.18** | -7.78 | -6.59 |  | -$3,231 | -$24,812 | $24,812 | -0.13 | 0.11 | 9% | -$15.69 | 1,581 | 206 | 127 | 5 | 1 | 1 min |
| 41 | NinjaBot Momentum | loses money | **-7.53** | -7.75 | -7.32 |  | -$1,916 | -$14,715 | $14,741 | -0.13 | 0.14 | 19% | -$16.97 | 867 | 113 | 61 | 33 | 0 | 15 min |
| 42 | NinjaBot Impulse | loses money | **-7.78** | -7.54 | -8.03 |  | -$1,347 | -$10,345 | $10,348 | -0.13 | 0.01 | 3% | -$16.01 | 646 | 84 | 98 | 18 | 0 | 5 min |
| 43 | OrderFlox VBreak2 Optimized | loses money | **-8.81** | -8.88 | -8.75 |  | -$8,100 | -$62,198 | $62,198 | -0.13 | 0.07 | 7% | -$16.56 | 3,755 | 489 | 76 | 24 | 0 | 1 min |
| 44 | NinjaBot Volatility Optimized Hold-Limited | loses money | **-8.91** | -8.62 | -9.21 |  | -$3,835 | -$29,446 | $29,446 | -0.13 | 0.18 | 26% | -$15.52 | 1,897 | 247 | 60 | 46 | 0 | 5 min |
| 45 | NinjaBot Volatility | loses money | **-9.25** | -8.87 | -9.63 |  | -$3,146 | -$24,159 | $24,159 | -0.13 | 0.14 | 22% | -$15.29 | 1,580 | 206 | 79 | 36 | 0 | 5 min |
| 46 | NinjaBot Trend | loses money | **-12.25** | -12.39 | -12.11 |  | -$4,678 | -$35,919 | $35,919 | -0.13 | 0.11 | 15% | -$16.98 | 2,115 | 275 | 147 | 38 | 0 | 15 min |
| 47 | NinjaBot TS4 | loses money | **-14.41** | -14.58 | -14.24 |  | -$5,823 | -$44,715 | $44,715 | -0.13 | 0.01 | 4% | -$14.12 | 3,166 | 412 | 220 | 26 | 0 | 1 min |
| 48 | ATS Strategy 133 Optimized | loses money | **-14.45** | -15.41 | -13.50 |  | -$2,424 | -$18,612 | $18,612 | -0.13 | 0.00 | 2% | -$15.89 | 1,171 | 153 | 138 | 8 | 1 | 124 min |
| 49 | ATS Strategy 3 Enhanced Optimized | loses money | **-18.38** | -18.46 | -18.30 |  | -$5,552 | -$42,633 | $42,636 | -0.13 | 0.07 | 34% | -$16.01 | 2,663 | 347 | 18 | 47 | 0 | 135 min |
| 50 | OrderFlox VBreak2 | loses money | **-19.08** | -17.77 | -20.38 |  | -$17,464 | -$134,099 | $134,099 | -0.13 | 0.07 | 8% | -$13.40 | 10,011 | 1,304 | 90 | 42 | 0 | 1 min |

Not ranked: ATS Strategy 120a Enhanced Optimized (no setting trades at least 20 times a year). NinjaBot Range and OrderFlox MORB V1 Overnight Optimized (lost money in the first search, no valid accurate run: a trade filled after the strategy's own cut-off time (missing one-minute bars), so the accurate run does not count). OrderFlox VORB and OrderFlox VORB Optimized (needs 120 earlier days with every one-minute bar of its trading window; the data has none).

## ZB

30-Year T-Bond. Capital for one contract: $12,210 (three times the initial margin of 8 December). 54 strategies ranked, none passed.

| # | Strategy | Result | Score | Sharpe, all years | Sharpe since 2024 | Test over time, 2021 to 2024 | Net a year | Net, all years | Largest drawdown | Calmar | Profit factor | Winners | Average trade | Trades | Trades a year | Longest losing streak | Minutes held, average | Size limit, one order | Bars |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | [ATS Strategy 4 Enhanced Optimized][Strategy4EnhancedOptimized-ZB] | loses money | **-0.11** | -0.26 | 0.04 | -0.65 | -$1,030 | -$8,016 | $17,100 | -0.06 | 0.89 | 40% | -$27.45 | 292 | 38 | 9 | 603 | 0 | 55 min |
| 2 | OrderFlox PressureFlow | loses money | **-0.39** | -0.20 | -0.57 | -1.08 | -$547 | -$4,254 | $12,712 | -0.04 | 0.91 | 43% | -$15.53 | 274 | 35 | 8 | 227 | 0 | 1 min |
| 3 | ATS Strategy 134 Optimized | loses money | **-0.67** | -0.76 | -0.58 | -1.28 | -$4,660 | -$36,259 | $42,612 | -0.11 | 0.79 | 34% | -$56.04 | 647 | 83 | 20 | 415 | 0 | 21 min |
| 4 | ATS Strategy 223 (published rules) | loses money | **-0.87** | -1.02 | -0.73 |  | -$2,163 | -$16,830 | $18,465 | -0.12 | 0.66 | 34% | -$43.04 | 391 | 50 | 11 | 90 | 1 | 1 min |
| 5 | ATS Strategy 159 Optimized | loses money | **-0.91** | -0.93 | -0.89 |  | -$4,074 | -$31,707 | $31,921 | -0.13 | 0.64 | 25% | -$51.22 | 619 | 80 | 15 | 156 | 0 | 8 min |
| 6 | ATS Strategy 4455 Optimized | loses money | **-0.96** | -0.90 | -1.02 |  | -$1,103 | -$8,585 | $8,650 | -0.13 | 0.12 | 25% | -$47.70 | 180 | 23 | 22 | 179 | 0 | 22 min |
| 7 | OrderFlox PressureFlow Optimized | loses money | **-1.21** | -1.00 | -1.42 |  | -$2,486 | -$19,349 | $22,384 | -0.11 | 0.70 | 34% | -$49.87 | 388 | 50 | 12 | 102 | 1 | 1 min |
| 8 | ATS Strategy 101v2 Optimized | loses money | **-1.24** | -0.59 | -1.89 |  | -$3,158 | -$24,572 | $36,608 | -0.09 | 0.80 | 45% | -$57.55 | 427 | 55 | 9 | 477 | 0 | 90 min |
| 9 | NinjaBot Impulse Optimized | loses money | **-1.38** | -0.99 | -1.77 |  | -$5,116 | -$39,809 | $40,832 | -0.13 | 0.77 | 39% | -$60.41 | 659 | 85 | 12 | 307 | 0 | 5 min |
| 10 | ATS Strategy 185 (published rules) | loses money | **-1.44** | -1.07 | -1.80 |  | -$4,111 | -$31,987 | $34,180 | -0.12 | 0.65 | 39% | -$70.77 | 452 | 58 | 11 | 496 | 0 | 60 min |
| 11 | ATS Strategy 120a Enhanced Optimized | loses money | **-1.65** | -1.46 | -1.84 |  | -$14,393 | -$112,000 | $112,198 | -0.13 | 0.79 | 49% | -$57.23 | 1,957 | 251 | 10 | 344 | 0 | 60 min |
| 12 | ATS Strategy 115 Optimized | loses money | **-1.65** | -1.56 | -1.74 |  | -$16,356 | -$127,278 | $128,838 | -0.13 | 0.79 | 42% | -$51.49 | 2,472 | 318 | 12 | 373 | 0 | 60 min |
| 13 | OrderFlox VBreak1 Optimized | loses money | **-1.66** | -1.60 | -1.73 |  | -$5,700 | -$44,357 | $44,993 | -0.13 | 0.66 | 36% | -$68.45 | 648 | 83 | 12 | 149 | 0 | 1 min |
| 14 | ATS Strategy 120b Optimized *(standard fills)* | loses money | **-1.68** | -1.62 | -1.75 |  | -$11,816 | -$91,947 | $96,920 | -0.12 | 0.69 | 43% | -$78.05 | 1,178 | 151 | 12 | 364 | 0 | 80 min |
| 15 | OrderFlox VBreak1 | loses money | **-1.81** | -1.45 | -2.17 |  | -$6,265 | -$48,750 | $51,949 | -0.12 | 0.67 | 42% | -$68.37 | 713 | 92 | 12 | 196 | 0 | 1 min |
| 16 | ATS Strategy 120a Optimized | loses money | **-1.82** | -1.80 | -1.85 |  | -$21,283 | -$165,622 | $171,719 | -0.12 | 0.76 | 46% | -$70.69 | 2,343 | 301 | 10 | 559 | 0 | 60 min |
| 17 | ATS Strategy 2 Enhanced Optimized | loses money | **-1.88** | -1.96 | -1.80 |  | -$2,507 | -$19,508 | $19,813 | -0.13 | 0.52 | 45% | -$62.33 | 313 | 40 | 6 | 77 | 0 | 75 min |
| 18 | NinjaBot Momentum Optimized | loses money | **-1.91** | -2.09 | -1.73 |  | -$7,264 | -$56,528 | $57,533 | -0.13 | 0.61 | 39% | -$61.64 | 917 | 118 | 18 | 47 | 2 | 15 min |
| 19 | OrderFlox VORB | loses money | **-2.03** | -1.76 | -2.30 |  | -$8,749 | -$68,084 | $69,578 | -0.13 | 0.68 | 34% | -$63.81 | 1,067 | 137 | 17 | 133 | 0 | 1 min |
| 20 | ATS Strategy 120c Optimized *(standard fills)* | loses money | **-2.07** | -2.11 | -2.03 |  | -$22,408 | -$174,374 | $180,168 | -0.12 | 0.73 | 45% | -$74.17 | 2,351 | 302 | 12 | 329 | 0 | 100 min |
| 21 | OrderFlox MORB V2 Overnight Optimized | loses money | **-2.14** | -1.56 | -2.72 |  | -$6,036 | -$46,974 | $51,666 | -0.12 | 0.69 | 35% | -$56.73 | 828 | 106 | 13 | 160 | 0 | 1 min |
| 22 | NinjaBot Trend Optimized | loses money | **-2.17** | -1.93 | -2.42 |  | -$6,688 | -$52,046 | $52,646 | -0.13 | 0.60 | 40% | -$61.01 | 853 | 110 | 17 | 53 | 2 | 15 min |
| 23 | OrderFlox MORB V1 Overnight Optimized | loses money | **-2.18** | -2.10 | -2.27 |  | -$6,501 | -$50,587 | $50,677 | -0.13 | 0.57 | 24% | -$80.55 | 628 | 81 | 21 | 113 | 0 | 2 min |
| 24 | ATS Strategy 1 Enhanced Optimized | loses money | **-2.23** | -2.03 | -2.44 |  | -$7,727 | -$60,132 | $60,224 | -0.13 | 0.63 | 56% | -$59.07 | 1,018 | 131 | 8 | 151 | 0 | 28 min |
| 25 | ATS Strategy 5 Enhanced Optimized | loses money | **-2.27** | -2.04 | -2.50 |  | -$12,025 | -$93,578 | $93,947 | -0.13 | 0.62 | 27% | -$82.52 | 1,134 | 146 | 16 | 245 | 0 | 22 min |
| 26 | ATS Strategy 184 (published rules) | loses money | **-2.52** | -1.98 | -3.05 |  | -$7,237 | -$56,314 | $56,524 | -0.13 | 0.47 | 33% | -$87.31 | 645 | 83 | 12 | 227 | 0 | 60 min |
| 27 | ATS Strategy 287 (published rules) | loses money | **-2.61** | -2.15 | -3.07 |  | -$13,857 | -$107,828 | $108,264 | -0.13 | 0.66 | 35% | -$56.75 | 1,900 | 244 | 13 | 367 | 0 | 60 min |
| 28 | ATS Strategy 3 Enhanced (July) Optimized | loses money | **-2.81** | -2.32 | -3.29 |  | -$25,328 | -$197,096 | $197,096 | -0.13 | 0.71 | 38% | -$71.18 | 2,769 | 356 | 15 | 338 | 0 | 47 min |
| 29 | ATS Strategy 210B Optimized | loses money | **-2.86** | -2.27 | -3.45 |  | -$15,272 | -$118,842 | $118,842 | -0.13 | 0.64 | 37% | -$70.28 | 1,691 | 217 | 13 | 253 | 0 | 60 min |
| 30 | OrderFlox VORB Optimized | loses money | **-2.99** | -2.76 | -3.21 |  | -$8,885 | -$69,141 | $69,566 | -0.13 | 0.54 | 25% | -$68.80 | 1,005 | 129 | 24 | 71 | 0 | 1 min |
| 31 | NinjaBot Volatility Optimized | loses money | **-3.03** | -2.43 | -3.63 |  | -$14,697 | -$114,371 | $115,505 | -0.13 | 0.67 | 33% | -$59.63 | 1,918 | 246 | 15 | 107 | 1 | 5 min |
| 32 | ATS Strategy 210A Optimized | loses money | **-3.23** | -2.45 | -4.02 |  | -$16,631 | -$129,421 | $129,421 | -0.13 | 0.63 | 36% | -$70.95 | 1,824 | 234 | 14 | 228 | 0 | 60 min |
| 33 | ATS Strategy 182 (published rules) | loses money | **-3.33** | -2.69 | -3.97 |  | -$11,196 | -$87,121 | $88,513 | -0.13 | 0.49 | 32% | -$72.30 | 1,205 | 155 | 17 | 185 | 0 | 60 min |
| 34 | NinjaBot TS4 Optimized Hold-Limited | loses money | **-3.40** | -2.63 | -4.17 |  | -$12,930 | -$100,618 | $101,396 | -0.13 | 0.61 | 73% | -$53.32 | 1,887 | 242 | 6 | 97 | 0 | 1 min |
| 35 | NinjaBot TS4 Optimized | loses money | **-3.41** | -2.66 | -4.16 |  | -$13,549 | -$105,436 | $105,563 | -0.13 | 0.64 | 67% | -$57.93 | 1,820 | 234 | 8 | 94 | 0 | 1 min |
| 36 | ATS Strategy 112 Optimized | loses money | **-3.53** | -3.86 | -3.20 |  | -$1,984 | -$15,436 | $15,436 | -0.13 | 0.18 | 6% | -$61.74 | 250 | 32 | 44 | 9 | 0 | 8 min |
| 37 | NinjaBot Momentum | loses money | **-3.66** | -3.71 | -3.60 |  | -$7,772 | -$60,481 | $60,633 | -0.13 | 0.47 | 40% | -$63.60 | 951 | 122 | 13 | 19 | 2 | 15 min |
| 38 | NinjaBot Volatility Optimized Hold-Limited | loses money | **-3.78** | -3.74 | -3.82 |  | -$17,080 | -$132,916 | $133,180 | -0.13 | 0.52 | 54% | -$68.37 | 1,944 | 250 | 10 | 32 | 3 | 5 min |
| 39 | NinjaBot Volatility | loses money | **-3.80** | -3.77 | -3.84 |  | -$16,342 | -$127,166 | $127,224 | -0.13 | 0.50 | 50% | -$68.63 | 1,853 | 238 | 13 | 28 | 3 | 5 min |
| 40 | ATS Strategy 130 Optimized | loses money | **-4.01** | -3.77 | -4.25 |  | -$2,091 | -$16,271 | $16,271 | -0.13 | 0.12 | 16% | -$72.31 | 225 | 29 | 29 | 10 | 0 | 7 min |
| 41 | NinjaBot Range Optimized | loses money | **-4.81** | -4.53 | -5.08 |  | -$16,284 | -$126,718 | $126,924 | -0.13 | 0.47 | 57% | -$65.52 | 1,934 | 249 | 6 | 122 | 0 | 5 min |
| 42 | NinjaBot Trend | loses money | **-5.02** | -5.41 | -4.62 |  | -$11,381 | -$88,563 | $88,578 | -0.13 | 0.39 | 29% | -$67.09 | 1,320 | 170 | 16 | 18 | 0 | 15 min |
| 43 | OrderFlox VBreak2 Optimized | loses money | **-5.30** | -5.54 | -5.05 |  | -$9,903 | -$77,066 | $77,066 | -0.13 | 0.24 | 11% | -$68.14 | 1,131 | 145 | 38 | 16 | 0 | 1 min |
| 44 | ATS Strategy 131 Optimized | loses money | **-6.41** | -5.82 | -7.00 |  | -$10,634 | -$82,754 | $82,754 | -0.13 | 0.26 | 21% | -$70.79 | 1,169 | 150 | 29 | 16 | 0 | 16 min |
| 45 | OrderFlox VBreak2 | loses money | **-6.95** | -7.20 | -6.71 |  | -$18,900 | -$147,077 | $147,158 | -0.13 | 0.31 | 58% | -$63.07 | 2,332 | 300 | 12 | 25 | 0 | 1 min |
| 46 | OrderFlox MORB V2 Optimized | loses money | **-7.97** | -7.45 | -8.50 |  | -$16,927 | -$131,719 | $131,913 | -0.13 | 0.27 | 7% | -$67.31 | 1,957 | 251 | 65 | 40 | 0 | 1 min |
| 47 | NinjaBot Impulse | loses money | **-9.44** | -9.52 | -9.37 |  | -$19,239 | -$149,710 | $149,710 | -0.13 | 0.03 | 7% | -$58.62 | 2,554 | 328 | 89 | 12 | 0 | 5 min |
| 48 | OrderFlox MORB V2 | loses money | **-10.68** | -9.77 | -11.60 |  | -$35,322 | -$274,867 | $274,963 | -0.13 | 0.30 | 10% | -$74.45 | 3,692 | 474 | 39 | 43 | 0 | 1 min |
| 49 | OrderFlox MORB V1 Optimized | loses money | **-13.09** | -11.21 | -14.97 |  | -$33,995 | -$264,540 | $264,540 | -0.13 | 0.25 | 8% | -$70.85 | 3,734 | 480 | 106 | 29 | 0 | 1 min |
| 50 | OrderFlox MORB V1 | loses money | **-13.10** | -11.14 | -15.05 |  | -$33,967 | -$264,319 | $264,432 | -0.13 | 0.25 | 7% | -$70.65 | 3,741 | 481 | 106 | 29 | 0 | 1 min |
| 51 | NinjaBot TS4 | loses money | **-13.66** | -13.66 | -13.66 |  | -$29,129 | -$226,675 | $226,675 | -0.13 | 0.01 | 3% | -$61.80 | 3,668 | 471 | 253 | 5 | 0 | 1 min |
| 52 | ATS Strategy 133 Optimized | loses money | **-15.30** | -15.21 | -15.40 |  | -$11,694 | -$91,003 | $91,003 | -0.13 | 0.00 | 1% | -$74.47 | 1,222 | 157 | 300 | 2 | 0 | 124 min |
| 53 | ATS Strategy 292 (published rules) | loses money | **-16.16** | -16.66 | -15.67 |  | -$49,470 | -$384,962 | $384,962 | -0.13 | 0.18 | 12% | -$70.42 | 5,467 | 703 | 68 | 6 | 0 | 1 min |
| 54 | ATS Strategy 3 Enhanced Optimized | loses money | **-16.26** | -16.22 | -16.31 |  | -$29,540 | -$229,872 | $229,872 | -0.13 | 0.32 | 36% | -$70.17 | 3,276 | 421 | 19 | 30 | 0 | 135 min |

Not ranked: NinjaBot Range (lost money in the first search, no valid accurate run: a trade filled after the strategy's own cut-off time (missing one-minute bars), so the accurate run does not count).

## FESX

Euro Stoxx 50. Capital for one contract: $15,507 (three times the initial margin of 8 December). 54 strategies ranked, none passed.

| # | Strategy | Result | Score | Sharpe, all years | Sharpe since 2024 | Test over time, 2021 to 2024 | Net a year | Net, all years | Largest drawdown | Calmar | Profit factor | Winners | Average trade | Trades | Trades a year | Longest losing streak | Minutes held, average | Size limit, one order | Bars |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | [OrderFlox PressureFlow][OpenPressureFlow-FESX] | loses money | **0.69** | -0.02 | 1.39 |  | -$43 | -$328 | $11,058 | 0.00 | 0.99 | 45% | -$1.26 | 261 | 34 | 8 | 269 | 2 | 1 min |
| 2 | ATS Strategy 185 (published rules) | failed the test over time | **0.43** | 0.31 | 0.55 | -0.94 | $970 | $7,446 | $3,881 | 0.25 | 1.19 | 51% | $26.88 | 277 | 36 | 9 | 439 | 0 | 60 min |
| 3 | ATS Strategy 134 Optimized | failed the test over time | **0.42** | 0.27 | 0.56 | -0.14 | $1,157 | $8,887 | $13,655 | 0.08 | 1.08 | 36% | $10.85 | 819 | 107 | 11 | 504 | 0 | 21 min |
| 4 | ATS Strategy 1 Enhanced Optimized | loses money | **0.28** | -0.10 | 0.67 | -1.45 | -$343 | -$2,636 | $11,912 | -0.03 | 0.97 | 32% | -$3.08 | 857 | 112 | 21 | 323 | 0 | 28 min |
| 5 | ATS Strategy 120b Optimized *(standard fills)* | loses money | **-0.04** | -0.13 | 0.06 |  | -$552 | -$4,242 | $12,784 | -0.04 | 0.97 | 49% | -$4.28 | 990 | 129 | 10 | 474 | 0 | 80 min |
| 6 | ATS Strategy 120a Optimized | loses money | **-0.12** | -0.31 | 0.06 |  | -$2,423 | -$18,605 | $26,783 | -0.09 | 0.95 | 51% | -$9.61 | 1,935 | 252 | 9 | 713 | 0 | 60 min |
| 7 | ATS Strategy 115 Optimized | loses money | **-0.14** | -0.30 | 0.02 |  | -$2,241 | -$17,207 | $34,421 | -0.07 | 0.95 | 43% | -$6.48 | 2,657 | 346 | 10 | 525 | 0 | 60 min |
| 8 | ATS Strategy 120a Enhanced Optimized | loses money | **-0.23** | -0.40 | -0.05 |  | -$2,733 | -$20,987 | $29,171 | -0.09 | 0.93 | 51% | -$11.63 | 1,805 | 235 | 9 | 687 | 0 | 60 min |
| 9 | OrderFlox VBreak1 Optimized | loses money | **-0.25** | -0.52 | 0.01 |  | -$1,752 | -$13,453 | $20,282 | -0.09 | 0.89 | 46% | -$13.77 | 977 | 127 | 12 | 295 | 1 | 1 min |
| 10 | ATS Strategy 5 Enhanced Optimized | loses money | **-0.26** | -0.56 | 0.04 |  | -$1,336 | -$10,261 | $14,453 | -0.09 | 0.79 | 32% | -$28.35 | 362 | 47 | 18 | 275 | 0 | 22 min |
| 11 | OrderFlox VBreak1 | loses money | **-0.31** | -0.54 | -0.08 | -1.10 | -$1,989 | -$15,272 | $24,023 | -0.08 | 0.88 | 48% | -$16.30 | 937 | 122 | 12 | 339 | 1 | 1 min |
| 12 | ATS Strategy 4455 Optimized | loses money | **-0.35** | -0.81 | 0.11 |  | -$2,356 | -$18,089 | $22,027 | -0.11 | 0.70 | 39% | -$40.92 | 442 | 58 | 11 | 383 | 0 | 22 min |
| 13 | ATS Strategy 4 Enhanced Optimized | loses money | **-0.42** | -0.48 | -0.36 |  | -$1,444 | -$11,091 | $18,590 | -0.08 | 0.83 | 40% | -$19.56 | 567 | 74 | 14 | 355 | 0 | 55 min |
| 14 | NinjaBot Momentum Optimized | loses money | **-0.59** | -0.89 | -0.29 |  | -$798 | -$6,125 | $7,632 | -0.10 | 0.72 | 43% | -$16.38 | 374 | 49 | 13 | 32 | 1 | 15 min |
| 15 | NinjaBot Impulse Optimized | loses money | **-0.62** | -0.93 | -0.32 |  | -$2,989 | -$22,952 | $30,003 | -0.10 | 0.75 | 40% | -$44.65 | 514 | 67 | 11 | 566 | 0 | 5 min |
| 16 | ATS Strategy 184 (published rules) | loses money | **-0.66** | -0.40 | -0.93 |  | -$841 | -$6,460 | $9,038 | -0.09 | 0.84 | 44% | -$18.73 | 345 | 45 | 9 | 250 | 0 | 60 min |
| 17 | ATS Strategy 210A Optimized | loses money | **-0.73** | -0.72 | -0.74 |  | -$3,228 | -$24,785 | $30,005 | -0.11 | 0.86 | 40% | -$16.91 | 1,466 | 191 | 15 | 313 | 0 | 60 min |
| 18 | ATS Strategy 210B Optimized | loses money | **-0.75** | -0.68 | -0.82 |  | -$3,180 | -$24,417 | $29,950 | -0.11 | 0.86 | 41% | -$17.68 | 1,381 | 180 | 11 | 349 | 0 | 60 min |
| 19 | ATS Strategy 159 Optimized | loses money | **-0.83** | -1.15 | -0.50 |  | -$3,529 | -$27,094 | $28,059 | -0.13 | 0.69 | 36% | -$24.28 | 1,116 | 145 | 12 | 153 | 0 | 8 min |
| 20 | ATS Strategy 182 (published rules) | loses money | **-0.92** | -0.83 | -1.02 |  | -$1,822 | -$13,991 | $14,166 | -0.13 | 0.75 | 41% | -$19.17 | 730 | 95 | 14 | 125 | 0 | 60 min |
| 21 | ATS Strategy 101v2 Optimized | loses money | **-0.94** | -0.90 | -0.97 |  | -$609 | -$4,675 | $5,298 | -0.11 | 0.69 | 23% | -$19.89 | 235 | 31 | 14 | 70 | 0 | 90 min |
| 22 | ATS Strategy 3 Enhanced (July) Optimized | loses money | **-0.95** | -0.91 | -0.99 |  | -$7,018 | -$53,888 | $64,077 | -0.11 | 0.87 | 40% | -$19.01 | 2,835 | 369 | 16 | 510 | 0 | 47 min |
| 23 | OrderFlox VORB *(one setting)* | loses money | **-1.01** | -1.24 | -0.79 | -1.70 | -$5,343 | -$41,028 | $45,099 | -0.12 | 0.82 | 35% | -$23.65 | 1,735 | 226 | 14 | 242 | 1 | 1 min |
| 24 | OrderFlox PressureFlow Optimized | loses money | **-1.08** | -1.26 | -0.90 |  | -$2,573 | -$19,756 | $21,614 | -0.12 | 0.72 | 32% | -$30.44 | 649 | 85 | 12 | 141 | 1 | 1 min |
| 25 | OrderFlox MORB V2 Overnight Optimized | loses money | **-1.09** | -1.13 | -1.05 |  | -$2,760 | -$21,189 | $21,701 | -0.13 | 0.76 | 41% | -$22.30 | 950 | 124 | 13 | 186 | 1 | 1 min |
| 26 | ATS Strategy 120c Optimized *(standard fills)* | loses money | **-1.15** | -0.90 | -1.40 |  | -$5,166 | -$39,671 | $46,369 | -0.11 | 0.86 | 46% | -$20.71 | 1,916 | 250 | 10 | 378 | 0 | 100 min |
| 27 | OrderFlox MORB V2 Optimized | loses money | **-1.15** | -1.55 | -0.75 |  | -$6,871 | -$52,759 | $55,711 | -0.12 | 0.79 | 30% | -$27.31 | 1,932 | 252 | 24 | 219 | 1 | 1 min |
| 28 | ATS Strategy 2 Enhanced Optimized | loses money | **-1.15** | -0.97 | -1.34 |  | -$927 | -$7,116 | $9,186 | -0.10 | 0.72 | 48% | -$24.29 | 293 | 38 | 9 | 165 | 0 | 75 min |
| 29 | ATS Strategy 287 (published rules) | loses money | **-1.19** | -1.08 | -1.30 |  | -$5,379 | -$41,302 | $44,305 | -0.12 | 0.77 | 40% | -$29.52 | 1,399 | 182 | 10 | 308 | 0 | 60 min |
| 30 | NinjaBot Range Optimized | loses money | **-1.43** | -1.41 | -1.45 |  | -$1,948 | -$14,956 | $16,250 | -0.12 | 0.68 | 51% | -$25.09 | 596 | 78 | 6 | 88 | 0 | 5 min |
| 31 | OrderFlox MORB V1 Overnight Optimized | loses money | **-1.51** | -1.42 | -1.59 |  | -$3,229 | -$24,792 | $25,957 | -0.12 | 0.72 | 37% | -$27.30 | 908 | 118 | 13 | 171 | 1 | 2 min |
| 32 | NinjaBot Volatility Optimized | loses money | **-1.53** | -1.78 | -1.27 |  | -$5,225 | -$40,121 | $40,507 | -0.13 | 0.72 | 34% | -$23.77 | 1,688 | 220 | 20 | 111 | 2 | 5 min |
| 33 | NinjaBot Trend Optimized | loses money | **-1.55** | -1.66 | -1.44 |  | -$3,136 | -$24,077 | $25,306 | -0.12 | 0.66 | 40% | -$25.45 | 946 | 123 | 12 | 61 | 1 | 15 min |
| 34 | ATS Strategy 223 (published rules) | loses money | **-1.57** | -1.09 | -2.05 |  | -$1,210 | -$9,293 | $9,399 | -0.13 | 0.61 | 33% | -$24.01 | 387 | 50 | 17 | 71 | 0 | 1 min |
| 35 | OrderFlox MORB V2 | loses money | **-1.65** | -2.03 | -1.26 |  | -$7,251 | -$55,675 | $55,745 | -0.13 | 0.73 | 26% | -$28.80 | 1,933 | 252 | 31 | 138 | 0 | 1 min |
| 36 | NinjaBot TS4 Optimized Hold-Limited | loses money | **-1.67** | -1.93 | -1.41 |  | -$4,912 | -$37,721 | $38,401 | -0.13 | 0.67 | 77% | -$23.72 | 1,590 | 207 | 4 | 112 | 0 | 1 min |
| 37 | ATS Strategy 112 Optimized | loses money | **-1.80** | -1.70 | -1.89 |  | -$986 | -$7,571 | $7,640 | -0.13 | 0.50 | 12% | -$23.37 | 324 | 42 | 30 | 32 | 0 | 8 min |
| 38 | OrderFlox VORB Optimized | loses money | **-1.97** | -1.87 | -2.06 |  | -$5,755 | -$44,193 | $44,671 | -0.13 | 0.72 | 26% | -$25.75 | 1,716 | 223 | 23 | 166 | 1 | 1 min |
| 39 | NinjaBot TS4 Optimized | loses money | **-1.99** | -2.03 | -1.94 |  | -$5,192 | -$39,867 | $40,075 | -0.13 | 0.70 | 69% | -$25.22 | 1,581 | 206 | 6 | 107 | 0 | 1 min |
| 40 | OrderFlox MORB V1 | loses money | **-2.07** | -2.41 | -1.73 |  | -$8,970 | -$68,873 | $69,586 | -0.13 | 0.70 | 27% | -$35.63 | 1,933 | 252 | 25 | 171 | 1 | 1 min |
| 41 | OrderFlox MORB V1 Optimized | loses money | **-2.07** | -2.41 | -1.73 |  | -$8,970 | -$68,873 | $69,586 | -0.13 | 0.70 | 27% | -$35.63 | 1,933 | 252 | 25 | 171 | 1 | 1 min |
| 42 | NinjaBot Momentum | loses money | **-2.22** | -2.34 | -2.10 |  | -$2,708 | -$20,795 | $22,597 | -0.12 | 0.54 | 38% | -$32.24 | 645 | 84 | 14 | 41 | 1 | 15 min |
| 43 | ATS Strategy 130 Optimized | loses money | **-2.49** | -2.06 | -2.93 |  | -$662 | -$5,086 | $5,095 | -0.13 | 0.34 | 47% | -$28.26 | 180 | 23 | 11 | 35 | 2 | 7 min |
| 44 | ATS Strategy 131 Optimized | loses money | **-2.58** | -2.65 | -2.52 |  | -$2,611 | -$20,045 | $20,455 | -0.13 | 0.50 | 35% | -$24.18 | 829 | 108 | 16 | 18 | 0 | 16 min |
| 45 | NinjaBot Volatility Optimized Hold-Limited | loses money | **-2.61** | -2.47 | -2.74 |  | -$5,647 | -$43,363 | $43,391 | -0.13 | 0.67 | 59% | -$23.03 | 1,883 | 245 | 8 | 39 | 2 | 5 min |
| 46 | NinjaBot Trend | loses money | **-3.27** | -3.30 | -3.25 |  | -$4,048 | -$31,085 | $31,555 | -0.13 | 0.51 | 30% | -$26.37 | 1,179 | 154 | 24 | 35 | 1 | 15 min |
| 47 | OrderFlox VBreak2 Optimized | loses money | **-3.38** | -3.39 | -3.37 |  | -$3,998 | -$30,700 | $30,977 | -0.13 | 0.45 | 42% | -$31.52 | 974 | 127 | 17 | 54 | 1 | 1 min |
| 48 | NinjaBot Impulse | loses money | **-3.99** | -4.21 | -3.77 |  | -$2,915 | -$22,379 | $22,479 | -0.13 | 0.21 | 75% | -$23.58 | 949 | 124 | 8 | 13 | 0 | 5 min |
| 49 | OrderFlox VBreak2 | loses money | **-4.87** | -4.78 | -4.96 |  | -$10,259 | -$78,777 | $79,193 | -0.13 | 0.55 | 64% | -$27.21 | 2,895 | 377 | 9 | 60 | 1 | 1 min |
| 50 | NinjaBot TS4 | loses money | **-5.30** | -6.30 | -4.31 |  | -$6,385 | -$49,029 | $49,029 | -0.13 | 0.22 | 45% | -$22.86 | 2,145 | 279 | 11 | 15 | 0 | 1 min |
| 51 | ATS Strategy 3 Enhanced Optimized | loses money | **-6.13** | -5.75 | -6.51 |  | -$8,150 | -$62,581 | $62,659 | -0.13 | 0.53 | 40% | -$27.30 | 2,292 | 298 | 19 | 41 | 1 | 135 min |
| 52 | NinjaBot Volatility | loses money | **-6.63** | -6.39 | -6.86 |  | -$6,594 | -$50,635 | $50,635 | -0.13 | 0.32 | 30% | -$28.05 | 1,805 | 235 | 26 | 7 | 2 | 5 min |
| 53 | ATS Strategy 133 Optimized | loses money | **-11.93** | -11.87 | -11.99 |  | -$4,234 | -$32,514 | $32,546 | -0.13 | 0.11 | 11% | -$30.44 | 1,068 | 139 | 58 | 1 | 2 | 124 min |
| 54 | ATS Strategy 292 (published rules) | loses money | **-25.19** | -25.18 | -25.21 |  | -$39,455 | -$302,959 | $303,089 | -0.13 | 0.24 | 15% | -$28.14 | 10,768 | 1,402 | 57 | 6 | 1 | 1 min |

Not ranked: NinjaBot Range (no setting trades at least 20 times a year).

## ZQ

30-Day Fed Funds. Capital for one contract: $741 (three times the initial margin of 8 December). 41 strategies ranked, none passed.

| # | Strategy | Result | Score | Sharpe, all years | Sharpe since 2024 | Test over time, 2021 to 2024 | Net a year | Net, all years | Largest drawdown | Calmar | Profit factor | Winners | Average trade | Trades | Trades a year | Longest losing streak | Minutes held, average | Size limit, one order | Bars |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | [ATS Strategy 112 Optimized][Strategy112Optimized-ZQ] | loses money | **-0.89** | -1.18 | -0.60 | -1.66 | -$127 | -$984 | $1,078 | -0.12 | 0.55 | 49% | -$5.68 | 173 | 22 | 11 | 18 | 0 | 8 min |
| 2 | NinjaBot Range Optimized | loses money | **-2.35** | -2.44 | -2.27 | -3.03 | -$555 | -$4,296 | $4,296 | -0.13 | 0.07 | 11% | -$25.57 | 168 | 22 | 32 | 129 | 0 | 5 min |
| 3 | ATS Strategy 101v2 Optimized | loses money | **-2.92** | -3.11 | -2.74 | -4.09 | -$670 | -$5,187 | $5,187 | -0.13 | 0.05 | 3% | -$28.19 | 184 | 24 | 147 | 308 | 0 | 90 min |
| 4 | OrderFlox MORB V2 Optimized | loses money | **-3.41** | -3.41 | -3.40 |  | -$579 | -$4,486 | $4,486 | -0.13 | 0.03 | 7% | -$28.21 | 159 | 21 | 41 | 54 | 0 | 1 min |
| 5 | OrderFlox MORB V2 | loses money | **-3.44** | -3.46 | -3.42 |  | -$614 | -$4,752 | $4,752 | -0.13 | 0.03 | 7% | -$27.95 | 170 | 22 | 44 | 56 | 0 | 1 min |
| 6 | OrderFlox MORB V1 | loses money | **-3.73** | -3.78 | -3.67 |  | -$690 | -$5,344 | $5,361 | -0.13 | 0.03 | 7% | -$28.28 | 189 | 24 | 32 | 69 | 0 | 1 min |
| 7 | OrderFlox MORB V1 Optimized | loses money | **-3.76** | -3.80 | -3.71 |  | -$685 | -$5,300 | $5,317 | -0.13 | 0.03 | 6% | -$28.50 | 186 | 24 | 32 | 68 | 0 | 1 min |
| 8 | ATS Strategy 159 Optimized | loses money | **-4.14** | -3.88 | -4.40 |  | -$1,697 | -$13,140 | $13,146 | -0.13 | 0.08 | 5% | -$24.07 | 546 | 71 | 141 | 139 | 0 | 8 min |
| 9 | ATS Strategy 223 (published rules) | loses money | **-4.32** | -4.44 | -4.19 |  | -$963 | -$7,459 | $7,459 | -0.13 | 0.06 | 3% | -$26.08 | 286 | 37 | 99 | 34 | 0 | 1 min |
| 10 | ATS Strategy 2 Enhanced Optimized | loses money | **-4.45** | -4.34 | -4.57 |  | -$606 | -$4,695 | $4,695 | -0.13 | 0.02 | 7% | -$26.67 | 176 | 23 | 68 | 136 | 0 | 75 min |
| 11 | ATS Strategy 4 Enhanced Optimized | loses money | **-4.63** | -4.48 | -4.77 |  | -$1,470 | -$11,383 | $11,383 | -0.13 | 0.05 | 3% | -$26.60 | 428 | 55 | 145 | 491 | 0 | 55 min |
| 12 | NinjaBot Impulse | loses money | **-4.71** | -4.70 | -4.72 |  | -$903 | -$6,989 | $6,989 | -0.13 | 0.02 | 4% | -$20.92 | 334 | 43 | 48 | 59 | 0 | 5 min |
| 13 | ATS Strategy 4455 Optimized | loses money | **-5.12** | -4.85 | -5.40 |  | -$1,585 | -$12,270 | $12,270 | -0.13 | 0.05 | 3% | -$26.97 | 455 | 59 | 91 | 426 | 0 | 22 min |
| 14 | ATS Strategy 130 Optimized | loses money | **-5.85** | -5.55 | -6.15 |  | -$878 | -$6,798 | $6,798 | -0.13 | 0.00 | 0% | -$29.68 | 229 | 30 | 229 | 52 | 0 | 7 min |
| 15 | NinjaBot Volatility | loses money | **-6.26** | -5.48 | -7.04 |  | -$1,295 | -$10,028 | $10,028 | -0.13 | 0.04 | 3% | -$25.78 | 389 | 50 | 91 | 72 | 0 | 5 min |
| 16 | ATS Strategy 185 (published rules) | loses money | **-6.29** | -4.91 | -7.66 |  | -$1,196 | -$9,259 | $9,259 | -0.13 | 0.01 | 1% | -$27.15 | 341 | 44 | 154 | 429 | 0 | 60 min |
| 17 | NinjaBot Momentum Optimized | loses money | **-6.33** | -5.82 | -6.84 |  | -$1,075 | -$8,321 | $8,321 | -0.13 | 0.02 | 2% | -$25.68 | 324 | 42 | 111 | 31 | 0 | 15 min |
| 18 | NinjaBot TS4 | loses money | **-6.78** | -6.16 | -7.40 |  | -$1,343 | -$10,401 | $10,401 | -0.13 | 0.03 | 10% | -$24.47 | 425 | 55 | 51 | 288 | 0 | 1 min |
| 19 | NinjaBot Trend Optimized | loses money | **-7.59** | -6.94 | -8.24 |  | -$1,903 | -$14,734 | $14,734 | -0.13 | 0.03 | 2% | -$26.17 | 563 | 73 | 155 | 57 | 0 | 15 min |
| 20 | OrderFlox MORB V2 Overnight Optimized | loses money | **-8.55** | -8.19 | -8.92 |  | -$1,890 | -$14,635 | $14,635 | -0.13 | 0.00 | 0% | -$31.82 | 460 | 59 | 234 | 73 | 0 | 1 min |
| 21 | ATS Strategy 184 (published rules) | loses money | **-8.61** | -6.64 | -10.57 |  | -$1,692 | -$13,101 | $13,101 | -0.13 | 0.02 | 1% | -$25.44 | 515 | 67 | 163 | 228 | 0 | 60 min |
| 22 | ATS Strategy 1 Enhanced Optimized | loses money | **-8.61** | -7.38 | -9.85 |  | -$2,462 | -$19,058 | $19,058 | -0.13 | 0.04 | 2% | -$24.78 | 769 | 99 | 200 | 195 | 0 | 28 min |
| 23 | ATS Strategy 5 Enhanced Optimized | loses money | **-8.70** | -8.75 | -8.65 |  | -$2,378 | -$18,412 | $18,412 | -0.13 | 0.01 | 5% | -$24.88 | 740 | 96 | 107 | 194 | 0 | 22 min |
| 24 | NinjaBot Volatility Optimized Hold-Limited | loses money | **-8.76** | -7.66 | -9.85 |  | -$2,893 | -$22,398 | $22,398 | -0.13 | 0.03 | 3% | -$25.89 | 865 | 112 | 176 | 93 | 0 | 5 min |
| 25 | ATS Strategy 134 Optimized | loses money | **-9.34** | -7.90 | -10.78 |  | -$2,462 | -$19,059 | $19,059 | -0.13 | 0.06 | 3% | -$26.00 | 733 | 95 | 136 | 523 | 0 | 21 min |
| 26 | ATS Strategy 120b Optimized *(standard fills)* | loses money | **-9.39** | -8.74 | -10.04 |  | -$2,776 | -$21,495 | $21,495 | -0.13 | 0.04 | 3% | -$21.89 | 982 | 127 | 247 | 290 | 0 | 80 min |
| 27 | ATS Strategy 133 Optimized | loses money | **-9.85** | -10.41 | -9.29 |  | -$2,361 | -$18,282 | $18,282 | -0.13 | 0.01 | 5% | -$26.12 | 700 | 90 | 87 | 70 | 0 | 124 min |
| 28 | ATS Strategy 3 Enhanced (July) Optimized | loses money | **-10.26** | -7.69 | -12.82 |  | -$5,159 | -$39,940 | $39,940 | -0.13 | 0.07 | 4% | -$26.38 | 1,514 | 196 | 220 | 548 | 0 | 47 min |
| 29 | NinjaBot Volatility Optimized | loses money | **-10.67** | -9.51 | -11.83 |  | -$4,394 | -$34,019 | $34,019 | -0.13 | 0.03 | 2% | -$26.62 | 1,278 | 165 | 253 | 106 | 0 | 5 min |
| 30 | ATS Strategy 182 (published rules) | loses money | **-11.10** | -8.25 | -13.96 |  | -$2,905 | -$22,488 | $22,488 | -0.13 | 0.00 | 0% | -$25.88 | 869 | 112 | 277 | 114 | 0 | 60 min |
| 31 | NinjaBot Momentum | loses money | **-11.29** | -10.85 | -11.73 |  | -$3,972 | -$30,752 | $30,752 | -0.13 | 0.01 | 3% | -$26.67 | 1,153 | 149 | 235 | 48 | 0 | 15 min |
| 32 | OrderFlox MORB V1 Overnight Optimized | loses money | **-11.83** | -11.21 | -12.44 |  | -$3,162 | -$24,477 | $24,477 | -0.13 | 0.01 | 1% | -$30.75 | 796 | 103 | 483 | 94 | 0 | 2 min |
| 33 | ATS Strategy 210B Optimized | loses money | **-11.87** | -11.20 | -12.54 |  | -$6,080 | -$47,075 | $47,075 | -0.13 | 0.03 | 2% | -$28.29 | 1,664 | 215 | 388 | 143 | 0 | 60 min |
| 34 | ATS Strategy 210A Optimized | loses money | **-12.16** | -11.48 | -12.84 |  | -$6,927 | -$53,626 | $53,626 | -0.13 | 0.03 | 2% | -$29.37 | 1,826 | 236 | 403 | 116 | 0 | 60 min |
| 35 | ATS Strategy 287 (published rules) | loses money | **-12.55** | -8.97 | -16.14 |  | -$4,341 | -$33,605 | $33,605 | -0.13 | 0.03 | 1% | -$24.91 | 1,349 | 174 | 427 | 351 | 0 | 60 min |
| 36 | NinjaBot Trend | loses money | **-14.24** | -14.23 | -14.25 |  | -$7,466 | -$57,802 | $57,801 | -0.13 | 0.00 | 2% | -$26.26 | 2,201 | 284 | 248 | 28 | 0 | 15 min |
| 37 | ATS Strategy 115 Optimized | loses money | **-17.96** | -16.14 | -19.79 |  | -$9,986 | -$77,310 | $77,310 | -0.13 | 0.04 | 2% | -$26.11 | 2,961 | 382 | 415 | 299 | 0 | 60 min |
| 38 | ATS Strategy 120a Enhanced Optimized | loses money | **-18.44** | -14.57 | -22.31 |  | -$5,705 | -$44,172 | $44,172 | -0.13 | 0.06 | 6% | -$24.57 | 1,798 | 232 | 158 | 415 | 0 | 60 min |
| 39 | ATS Strategy 120a Optimized | loses money | **-18.63** | -16.75 | -20.50 |  | -$6,504 | -$50,354 | $50,354 | -0.13 | 0.06 | 5% | -$25.27 | 1,993 | 257 | 194 | 488 | 0 | 60 min |
| 40 | ATS Strategy 120c Optimized *(standard fills)* | loses money | **-20.77** | -18.26 | -23.29 |  | -$6,927 | -$53,626 | $53,626 | -0.13 | 0.04 | 4% | -$24.20 | 2,216 | 286 | 413 | 373 | 0 | 100 min |
| 41 | ATS Strategy 3 Enhanced Optimized | loses money | **-35.15** | -33.84 | -36.46 |  | -$8,619 | -$66,730 | $66,730 | -0.13 | 0.01 | 7% | -$27.34 | 2,441 | 315 | 88 | 199 | 0 | 135 min |

Not ranked: ATS Strategy 131 Optimized, ATS Strategy 292 (published rules), NinjaBot Impulse Optimized, NinjaBot TS4 Optimized, NinjaBot TS4 Optimized Hold-Limited, OrderFlox PressureFlow, OrderFlox PressureFlow Optimized, OrderFlox VBreak1 and OrderFlox VBreak1 Optimized (no setting trades at least 20 times a year). NinjaBot Range, OrderFlox VBreak2 and OrderFlox VBreak2 Optimized (ran, but a trade filled after the strategy's own cut-off time (too few one-minute bars), so no run counts). OrderFlox VORB and OrderFlox VORB Optimized (needs 120 earlier days with every one-minute bar of its trading window; the data has none).

## NG

Natural Gas. Capital for one contract: $11,051 (three times the initial margin of 8 December). 54 strategies ranked, 6 passed.

| # | Strategy | Result | Score | Sharpe, all years | Sharpe since 2024 | Test over time, 2021 to 2024 | Net a year | Net, all years | Largest drawdown | Calmar | Profit factor | Winners | Average trade | Trades | Trades a year | Longest losing streak | Minutes held, average | Size limit, one order | Bars |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | [OrderFlox PressureFlow][OpenPressureFlow-NG] | **passed**, size limit 0 | **0.84** | 0.60 | 1.07 | 0.26 | $5,467 | $42,501 | $14,201 | 0.38 | 1.18 | 48% | $46.60 | 912 | 117 | 11 | 230 | 0 | 1 min |
| 2 | [ATS Strategy 115 Optimized][Strategy115Optimized-NG] | **passed**, size limit 0 | **0.43** | 0.34 | 0.51 | 0.03 | $5,308 | $41,264 | $31,004 | 0.17 | 1.06 | 48% | $17.65 | 2,338 | 301 | 11 | 345 | 0 | 60 min |
| 3 | [ATS Strategy 134 Optimized][Strategy134Optimized-NG] | **passed**, size limit 0 | **0.28** | 0.52 | 0.04 | 0.44 | $5,222 | $40,592 | $11,643 | 0.45 | 1.26 | 34% | $71.72 | 566 | 73 | 13 | 314 | 0 | 21 min |
| 4 | [ATS Strategy 210A Optimized][Strategy210AOptimized-NG] | **passed**, size limit 0 | **0.16** | 0.22 | 0.09 | 0.30 | $2,387 | $18,555 | $17,114 | 0.14 | 1.04 | 45% | $8.31 | 2,232 | 287 | 12 | 205 | 0 | 60 min |
| 5 | [ATS Strategy 210B Optimized][Strategy210BOptimized-NG] | **passed**, size limit 0 | **0.11** | 0.27 | -0.04 | 0.77 | $3,778 | $29,372 | $32,742 | 0.12 | 1.06 | 42% | $12.93 | 2,272 | 292 | 14 | 255 | 0 | 60 min |
| 6 | [OrderFlox VBreak1][OpenVBreak1-NG] | **passed**, size limit 0 | **0.05** | 0.03 | 0.07 | 0.02 | $196 | $1,521 | $14,836 | 0.01 | 1.01 | 47% | $2.03 | 749 | 96 | 12 | 214 | 0 | 1 min |
| 7 | NinjaBot Impulse Optimized | failed the test over time | **0.72** | 0.62 | 0.83 | -0.05 | $3,343 | $25,992 | $9,609 | 0.35 | 1.51 | 50% | $127.41 | 204 | 26 | 10 | 335 | 0 | 5 min |
| 8 | OrderFlox PressureFlow Optimized | failed the test over time | **0.52** | 0.19 | 0.85 | -0.46 | $779 | $6,054 | $15,494 | 0.05 | 1.07 | 45% | $13.98 | 433 | 56 | 12 | 106 | 0 | 1 min |
| 9 | ATS Strategy 4455 Optimized | loses money | **0.45** | -0.06 | 0.97 | -0.18 | -$190 | -$1,477 | $14,484 | -0.01 | 0.96 | 33% | -$7.31 | 202 | 26 | 10 | 549 | 0 | 22 min |
| 10 | ATS Strategy 185 (published rules) | failed the test over time | **0.39** | 0.37 | 0.42 | -0.55 | $1,928 | $14,992 | $9,804 | 0.20 | 1.19 | 53% | $38.94 | 385 | 50 | 7 | 514 | 0 | 60 min |
| 11 | ATS Strategy 1 Enhanced Optimized | loses money | **0.33** | -0.05 | 0.70 | 0.35 | -$472 | -$3,668 | $33,601 | -0.01 | 0.98 | 44% | -$4.03 | 910 | 117 | 11 | 294 | 0 | 28 min |
| 12 | OrderFlox MORB V1 Overnight Optimized | loses money | **0.07** | -0.18 | 0.32 | -0.05 | -$518 | -$4,030 | $9,743 | -0.05 | 0.94 | 29% | -$7.92 | 509 | 65 | 22 | 131 | 0 | 2 min |
| 13 | ATS Strategy 3 Enhanced (July) Optimized | loses money | **0.04** | -0.22 | 0.30 | -0.18 | -$3,774 | -$29,334 | $59,613 | -0.06 | 0.96 | 45% | -$11.94 | 2,456 | 316 | 10 | 345 | 0 | 47 min |
| 14 | OrderFlox MORB V2 Overnight Optimized | loses money | **0.00** | -0.59 | 0.59 | -0.94 | -$3,241 | -$25,197 | $35,780 | -0.09 | 0.87 | 42% | -$28.83 | 874 | 112 | 14 | 187 | 0 | 1 min |
| 15 | OrderFlox VBreak1 Optimized | loses money | **-0.04** | -0.09 | 0.02 |  | -$612 | -$4,760 | $11,441 | -0.05 | 0.97 | 43% | -$7.18 | 663 | 85 | 8 | 172 | 0 | 1 min |
| 16 | ATS Strategy 101v2 Optimized | loses money | **-0.04** | -0.07 | -0.01 |  | -$964 | -$7,497 | $36,338 | -0.03 | 0.98 | 50% | -$9.30 | 806 | 104 | 7 | 435 | 0 | 90 min |
| 17 | ATS Strategy 159 Optimized | loses money | **-0.06** | -0.39 | 0.26 |  | -$1,800 | -$13,993 | $20,957 | -0.09 | 0.82 | 37% | -$24.38 | 574 | 74 | 14 | 126 | 0 | 8 min |
| 18 | OrderFlox VORB Optimized | loses money | **-0.17** | -0.34 | -0.01 |  | -$1,987 | -$15,449 | $24,094 | -0.08 | 0.94 | 30% | -$10.62 | 1,455 | 187 | 19 | 101 | 0 | 1 min |
| 19 | NinjaBot Volatility Optimized | loses money | **-0.20** | -0.37 | -0.04 |  | -$3,683 | -$28,634 | $30,658 | -0.12 | 0.94 | 40% | -$10.83 | 2,644 | 340 | 15 | 64 | 0 | 5 min |
| 20 | ATS Strategy 120a Enhanced Optimized | loses money | **-0.22** | -0.33 | -0.11 |  | -$4,942 | -$38,420 | $48,583 | -0.10 | 0.94 | 47% | -$19.63 | 1,957 | 252 | 8 | 368 | 0 | 60 min |
| 21 | ATS Strategy 4 Enhanced Optimized | loses money | **-0.25** | -0.53 | 0.03 |  | -$5,230 | -$40,656 | $50,370 | -0.10 | 0.80 | 40% | -$91.98 | 442 | 57 | 11 | 542 | 0 | 55 min |
| 22 | ATS Strategy 5 Enhanced Optimized | loses money | **-0.32** | -0.23 | -0.41 |  | -$889 | -$6,912 | $10,524 | -0.08 | 0.95 | 51% | -$6.60 | 1,047 | 135 | 12 | 94 | 0 | 22 min |
| 23 | ATS Strategy 120a Optimized | loses money | **-0.35** | -0.50 | -0.21 |  | -$9,156 | -$71,175 | $87,060 | -0.11 | 0.92 | 49% | -$30.35 | 2,345 | 302 | 9 | 578 | 0 | 60 min |
| 24 | ATS Strategy 223 (published rules) | loses money | **-0.40** | -0.31 | -0.50 |  | -$640 | -$4,977 | $6,648 | -0.10 | 0.87 | 45% | -$12.70 | 392 | 50 | 8 | 30 | 0 | 1 min |
| 25 | ATS Strategy 120b Optimized *(standard fills)* | loses money | **-0.41** | -0.51 | -0.30 |  | -$5,412 | -$42,070 | $44,207 | -0.12 | 0.88 | 47% | -$36.17 | 1,163 | 150 | 8 | 357 | 0 | 80 min |
| 26 | ATS Strategy 130 Optimized | loses money | **-0.44** | -0.08 | -0.79 |  | -$72 | -$561 | $2,448 | -0.03 | 0.95 | 39% | -$3.07 | 183 | 24 | 9 | 18 | 0 | 7 min |
| 27 | ATS Strategy 287 (published rules) | loses money | **-0.47** | -0.43 | -0.51 |  | -$3,890 | -$30,243 | $49,528 | -0.08 | 0.91 | 40% | -$14.83 | 2,040 | 262 | 12 | 303 | 0 | 60 min |
| 28 | NinjaBot TS4 Optimized | loses money | **-0.47** | -0.34 | -0.60 |  | -$2,665 | -$20,718 | $26,163 | -0.10 | 0.94 | 70% | -$10.85 | 1,910 | 246 | 5 | 85 | 0 | 1 min |
| 29 | NinjaBot Trend Optimized | loses money | **-0.48** | -0.44 | -0.53 |  | -$2,740 | -$21,303 | $21,303 | -0.13 | 0.89 | 44% | -$18.92 | 1,126 | 145 | 12 | 60 | 0 | 15 min |
| 30 | OrderFlox MORB V2 Optimized | loses money | **-0.55** | -0.66 | -0.43 |  | -$4,546 | -$35,343 | $41,673 | -0.11 | 0.88 | 24% | -$18.09 | 1,954 | 251 | 25 | 171 | 0 | 1 min |
| 31 | ATS Strategy 120c Optimized *(standard fills)* | loses money | **-0.57** | -0.57 | -0.57 |  | -$7,639 | -$59,385 | $60,407 | -0.13 | 0.90 | 47% | -$25.32 | 2,345 | 302 | 12 | 254 | 0 | 100 min |
| 32 | ATS Strategy 2 Enhanced Optimized | loses money | **-0.65** | -0.73 | -0.56 |  | -$1,825 | -$14,186 | $15,632 | -0.12 | 0.84 | 48% | -$21.89 | 648 | 83 | 11 | 104 | 0 | 75 min |
| 33 | OrderFlox VORB | loses money | **-0.73** | -0.51 | -0.95 |  | -$4,635 | -$36,035 | $44,720 | -0.10 | 0.90 | 36% | -$24.60 | 1,465 | 188 | 13 | 148 | 0 | 1 min |
| 34 | OrderFlox MORB V2 | loses money | **-0.88** | -1.01 | -0.75 |  | -$5,977 | -$46,462 | $51,232 | -0.12 | 0.82 | 22% | -$23.80 | 1,952 | 251 | 26 | 127 | 0 | 1 min |
| 35 | NinjaBot Momentum Optimized | loses money | **-0.91** | -0.23 | -1.60 |  | -$1,051 | -$8,166 | $20,836 | -0.05 | 0.94 | 47% | -$11.37 | 718 | 92 | 9 | 52 | 0 | 15 min |
| 36 | NinjaBot Trend | loses money | **-0.91** | -1.13 | -0.70 |  | -$2,966 | -$23,056 | $23,959 | -0.12 | 0.81 | 43% | -$20.08 | 1,148 | 148 | 9 | 37 | 0 | 15 min |
| 37 | ATS Strategy 182 (published rules) | loses money | **-0.99** | -0.82 | -1.15 |  | -$4,302 | -$33,445 | $34,909 | -0.12 | 0.81 | 44% | -$27.71 | 1,207 | 155 | 10 | 186 | 0 | 60 min |
| 38 | NinjaBot TS4 Optimized Hold-Limited | loses money | **-1.04** | -0.94 | -1.14 |  | -$6,385 | -$49,633 | $49,840 | -0.13 | 0.83 | 76% | -$25.19 | 1,970 | 253 | 4 | 70 | 0 | 1 min |
| 39 | ATS Strategy 131 Optimized | loses money | **-1.05** | -1.08 | -1.02 |  | -$2,627 | -$20,424 | $20,466 | -0.13 | 0.79 | 41% | -$15.93 | 1,282 | 165 | 14 | 18 | 0 | 16 min |
| 40 | OrderFlox VBreak2 | loses money | **-1.08** | -1.20 | -0.96 |  | -$4,632 | -$36,008 | $36,979 | -0.13 | 0.85 | 61% | -$14.18 | 2,539 | 327 | 8 | 47 | 0 | 1 min |
| 41 | ATS Strategy 184 (published rules) | loses money | **-1.25** | -0.99 | -1.51 |  | -$4,169 | -$32,408 | $36,875 | -0.11 | 0.68 | 43% | -$59.14 | 548 | 70 | 8 | 301 | 0 | 60 min |
| 42 | OrderFlox VBreak2 Optimized | loses money | **-1.29** | -1.09 | -1.49 |  | -$2,599 | -$20,208 | $21,428 | -0.12 | 0.80 | 46% | -$17.04 | 1,186 | 153 | 11 | 41 | 0 | 1 min |
| 43 | NinjaBot Volatility Optimized Hold-Limited | loses money | **-1.36** | -1.24 | -1.48 |  | -$11,860 | -$92,200 | $92,676 | -0.13 | 0.86 | 57% | -$23.82 | 3,871 | 498 | 9 | 47 | 0 | 5 min |
| 44 | NinjaBot Range Optimized | loses money | **-1.40** | -0.97 | -1.82 |  | -$13,419 | -$104,317 | $106,066 | -0.13 | 0.91 | 56% | -$15.10 | 6,908 | 889 | 9 | 112 | 0 | 5 min |
| 45 | NinjaBot Momentum | loses money | **-1.60** | -1.35 | -1.84 |  | -$3,673 | -$28,557 | $28,557 | -0.13 | 0.75 | 44% | -$34.36 | 831 | 107 | 9 | 35 | 0 | 15 min |
| 46 | OrderFlox MORB V1 Optimized | loses money | **-1.79** | -1.83 | -1.75 |  | -$8,115 | -$63,083 | $66,693 | -0.12 | 0.68 | 17% | -$32.28 | 1,954 | 251 | 31 | 91 | 0 | 1 min |
| 47 | OrderFlox MORB V1 | loses money | **-1.81** | -1.85 | -1.78 |  | -$8,168 | -$63,493 | $67,103 | -0.12 | 0.68 | 17% | -$32.49 | 1,954 | 251 | 31 | 91 | 0 | 1 min |
| 48 | ATS Strategy 112 Optimized | loses money | **-2.22** | -1.95 | -2.48 |  | -$2,898 | -$22,530 | $22,563 | -0.13 | 0.57 | 10% | -$32.65 | 690 | 89 | 35 | 25 | 0 | 8 min |
| 49 | NinjaBot Volatility | loses money | **-2.31** | -1.57 | -3.06 |  | -$7,703 | -$59,883 | $60,479 | -0.13 | 0.75 | 46% | -$32.06 | 1,868 | 240 | 11 | 24 | 1 | 5 min |
| 50 | ATS Strategy 3 Enhanced Optimized | loses money | **-3.09** | -2.98 | -3.20 |  | -$9,600 | -$74,628 | $75,151 | -0.13 | 0.77 | 44% | -$20.83 | 3,582 | 461 | 17 | 60 | 0 | 135 min |
| 51 | NinjaBot Impulse | loses money | **-3.95** | -3.80 | -4.11 |  | -$7,565 | -$58,809 | $59,197 | -0.13 | 0.53 | 77% | -$23.14 | 2,541 | 327 | 6 | 19 | 0 | 5 min |
| 52 | NinjaBot TS4 | loses money | **-5.98** | -5.75 | -6.21 |  | -$12,464 | -$96,889 | $97,070 | -0.13 | 0.45 | 75% | -$25.32 | 3,826 | 492 | 6 | 8 | 0 | 1 min |
| 53 | ATS Strategy 292 (published rules) | loses money | **-8.70** | -7.87 | -9.53 |  | -$34,797 | -$270,506 | $270,506 | -0.13 | 0.52 | 23% | -$26.39 | 10,252 | 1,319 | 32 | 6 | 0 | 1 min |
| 54 | ATS Strategy 133 Optimized | loses money | **-14.49** | -14.16 | -14.81 |  | -$10,944 | -$85,073 | $85,160 | -0.13 | 0.21 | 10% | -$25.33 | 3,359 | 432 | 82 | 1 | 0 | 124 min |

Not ranked: NinjaBot Range (lost money in the first search, no valid accurate run: a trade filled after the strategy's own cut-off time (missing one-minute bars), so the accurate run does not count).

## ZC

Corn. Capital for one contract: $3,630 (three times the initial margin of 8 December). 44 strategies ranked, none passed.

| # | Strategy | Result | Score | Sharpe, all years | Sharpe since 2024 | Test over time, 2021 to 2024 | Net a year | Net, all years | Largest drawdown | Calmar | Profit factor | Winners | Average trade | Trades | Trades a year | Longest losing streak | Minutes held, average | Size limit, one order | Bars |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | [ATS Strategy 101v2 Optimized][Strategy101v2Optimized-ZC] | loses money | **-0.45** | -0.87 | -0.03 | -1.01 | -$1,071 | -$8,101 | $8,539 | -0.13 | 0.72 | 44% | -$25.16 | 322 | 43 | 9 | 190 | 0 | 90 min |
| 2 | NinjaBot Impulse Optimized | loses money | **-0.69** | -0.95 | -0.43 | -1.85 | -$2,246 | -$16,990 | $21,116 | -0.11 | 0.76 | 44% | -$24.13 | 704 | 93 | 10 | 219 | 0 | 5 min |
| 3 | ATS Strategy 4455 Optimized | loses money | **-0.77** | -0.25 | -1.29 | -0.65 | -$403 | -$3,047 | $7,603 | -0.05 | 0.85 | 45% | -$19.92 | 153 | 20 | 8 | 990 | 0 | 22 min |
| 4 | OrderFlox VBreak1 | loses money | **-0.93** | -0.69 | -1.17 |  | -$1,103 | -$8,342 | $10,550 | -0.10 | 0.81 | 48% | -$16.99 | 491 | 65 | 11 | 179 | 0 | 1 min |
| 5 | OrderFlox PressureFlow | loses money | **-0.99** | -0.67 | -1.32 |  | -$633 | -$4,788 | $5,937 | -0.11 | 0.72 | 43% | -$23.47 | 204 | 27 | 9 | 132 | 0 | 1 min |
| 6 | ATS Strategy 134 Optimized | loses money | **-1.35** | -1.03 | -1.66 |  | -$2,477 | -$18,732 | $19,773 | -0.13 | 0.74 | 40% | -$23.41 | 800 | 106 | 19 | 187 | 0 | 21 min |
| 7 | OrderFlox PressureFlow Optimized | loses money | **-1.49** | -1.14 | -1.83 |  | -$897 | -$6,788 | $7,259 | -0.12 | 0.58 | 31% | -$33.27 | 204 | 27 | 10 | 82 | 0 | 1 min |
| 8 | OrderFlox VBreak1 Optimized | loses money | **-1.58** | -1.47 | -1.70 |  | -$1,762 | -$13,329 | $13,329 | -0.13 | 0.60 | 39% | -$34.35 | 388 | 51 | 12 | 128 | 0 | 1 min |
| 9 | OrderFlox MORB V2 Overnight Optimized | loses money | **-2.00** | -1.72 | -2.27 |  | -$2,652 | -$20,056 | $21,233 | -0.12 | 0.65 | 35% | -$27.59 | 727 | 96 | 12 | 662 | 0 | 1 min |
| 10 | ATS Strategy 120b Optimized *(standard fills)* | loses money | **-2.12** | -1.84 | -2.39 |  | -$4,670 | -$35,324 | $35,711 | -0.13 | 0.66 | 41% | -$30.80 | 1,147 | 152 | 12 | 163 | 0 | 80 min |
| 11 | OrderFlox VORB | loses money | **-2.41** | -2.33 | -2.49 |  | -$6,732 | -$50,914 | $51,237 | -0.13 | 0.64 | 38% | -$33.92 | 1,501 | 198 | 15 | 158 | 0 | 1 min |
| 12 | ATS Strategy 159 Optimized | loses money | **-2.41** | -2.02 | -2.80 |  | -$1,283 | -$9,702 | $9,702 | -0.13 | 0.26 | 18% | -$27.41 | 354 | 47 | 26 | 31 | 0 | 8 min |
| 13 | ATS Strategy 2 Enhanced Optimized | loses money | **-2.44** | -2.33 | -2.55 |  | -$1,100 | -$8,318 | $8,318 | -0.13 | 0.39 | 40% | -$33.81 | 246 | 33 | 14 | 47 | 0 | 75 min |
| 14 | NinjaBot Trend Optimized | loses money | **-2.47** | -2.20 | -2.74 |  | -$3,739 | -$28,277 | $28,354 | -0.13 | 0.58 | 38% | -$29.80 | 949 | 125 | 16 | 61 | 1 | 15 min |
| 15 | OrderFlox MORB V1 Overnight Optimized | loses money | **-2.47** | -2.43 | -2.50 |  | -$3,197 | -$24,177 | $24,257 | -0.13 | 0.54 | 26% | -$33.72 | 717 | 95 | 27 | 108 | 0 | 2 min |
| 16 | NinjaBot Momentum Optimized | loses money | **-2.51** | -1.94 | -3.07 |  | -$2,405 | -$18,187 | $18,187 | -0.13 | 0.62 | 41% | -$23.20 | 784 | 104 | 16 | 46 | 1 | 15 min |
| 17 | ATS Strategy 210B Optimized | loses money | **-2.57** | -1.75 | -3.39 |  | -$3,848 | -$29,107 | $30,104 | -0.13 | 0.66 | 38% | -$24.10 | 1,208 | 160 | 12 | 119 | 0 | 60 min |
| 18 | ATS Strategy 120a Enhanced Optimized | loses money | **-2.61** | -2.01 | -3.21 |  | -$8,483 | -$64,164 | $64,556 | -0.13 | 0.72 | 46% | -$34.15 | 1,879 | 248 | 9 | 218 | 0 | 60 min |
| 19 | ATS Strategy 210A Optimized | loses money | **-2.81** | -2.03 | -3.59 |  | -$4,271 | -$32,302 | $33,563 | -0.13 | 0.65 | 39% | -$24.87 | 1,299 | 172 | 12 | 109 | 0 | 60 min |
| 20 | ATS Strategy 115 Optimized | loses money | **-2.83** | -1.93 | -3.73 |  | -$7,293 | -$55,161 | $56,060 | -0.13 | 0.71 | 42% | -$25.01 | 2,206 | 292 | 11 | 171 | 0 | 60 min |
| 21 | ATS Strategy 120c Optimized *(standard fills)* | loses money | **-2.84** | -2.54 | -3.13 |  | -$11,559 | -$87,427 | $88,131 | -0.13 | 0.67 | 43% | -$38.48 | 2,272 | 300 | 13 | 202 | 0 | 100 min |
| 22 | ATS Strategy 3 Enhanced (July) Optimized | loses money | **-3.20** | -2.48 | -3.92 |  | -$11,505 | -$87,015 | $87,233 | -0.13 | 0.67 | 38% | -$30.63 | 2,841 | 376 | 13 | 169 | 0 | 47 min |
| 23 | NinjaBot Volatility Optimized | loses money | **-3.39** | -2.78 | -3.99 |  | -$7,602 | -$57,497 | $57,724 | -0.13 | 0.61 | 34% | -$32.28 | 1,781 | 235 | 14 | 111 | 0 | 5 min |
| 24 | NinjaBot Range Optimized | loses money | **-3.59** | -3.55 | -3.63 |  | -$4,184 | -$31,649 | $31,649 | -0.13 | 0.47 | 59% | -$27.64 | 1,145 | 151 | 9 | 126 | 0 | 5 min |
| 25 | ATS Strategy 223 (published rules) | loses money | **-3.80** | -3.12 | -4.48 |  | -$1,435 | -$10,854 | $10,912 | -0.13 | 0.26 | 22% | -$27.98 | 388 | 51 | 17 | 24 | 1 | 1 min |
| 26 | NinjaBot TS4 Optimized | loses money | **-4.05** | -3.35 | -4.75 |  | -$6,835 | -$51,697 | $51,832 | -0.13 | 0.57 | 66% | -$26.83 | 1,927 | 255 | 6 | 57 | 0 | 1 min |
| 27 | OrderFlox VORB Optimized | loses money | **-4.14** | -4.01 | -4.27 |  | -$6,704 | -$50,702 | $50,893 | -0.13 | 0.51 | 27% | -$33.12 | 1,531 | 202 | 26 | 71 | 0 | 1 min |
| 28 | ATS Strategy 130 Optimized | loses money | **-4.18** | -3.98 | -4.38 |  | -$880 | -$6,655 | $6,777 | -0.13 | 0.07 | 9% | -$35.78 | 186 | 25 | 49 | 2 | 1 | 7 min |
| 29 | NinjaBot TS4 Optimized Hold-Limited | loses money | **-4.19** | -3.59 | -4.79 |  | -$7,315 | -$55,328 | $55,488 | -0.13 | 0.49 | 71% | -$28.32 | 1,954 | 258 | 5 | 57 | 0 | 1 min |
| 30 | OrderFlox VBreak2 Optimized | loses money | **-4.30** | -4.22 | -4.37 |  | -$2,148 | -$16,246 | $16,246 | -0.13 | 0.24 | 49% | -$28.40 | 572 | 76 | 13 | 24 | 0 | 1 min |
| 31 | ATS Strategy 112 Optimized | loses money | **-4.40** | -4.42 | -4.37 |  | -$1,218 | -$9,211 | $9,211 | -0.13 | 0.18 | 6% | -$29.15 | 316 | 42 | 66 | 4 | 0 | 8 min |
| 32 | NinjaBot Volatility Optimized Hold-Limited | loses money | **-4.93** | -3.89 | -5.97 |  | -$7,552 | -$57,121 | $57,152 | -0.13 | 0.51 | 58% | -$30.14 | 1,895 | 251 | 7 | 34 | 1 | 5 min |
| 33 | NinjaBot Momentum | loses money | **-4.96** | -4.67 | -5.24 |  | -$3,988 | -$30,161 | $30,217 | -0.13 | 0.38 | 38% | -$32.57 | 926 | 122 | 24 | 18 | 0 | 15 min |
| 34 | OrderFlox VBreak2 | loses money | **-5.13** | -5.26 | -5.00 |  | -$3,524 | -$26,656 | $26,674 | -0.13 | 0.22 | 58% | -$29.59 | 901 | 119 | 7 | 28 | 0 | 1 min |
| 35 | NinjaBot Volatility | loses money | **-5.69** | -4.69 | -6.69 |  | -$7,621 | -$57,641 | $57,641 | -0.13 | 0.43 | 46% | -$30.86 | 1,868 | 247 | 13 | 20 | 1 | 5 min |
| 36 | ATS Strategy 131 Optimized | loses money | **-5.80** | -5.53 | -6.07 |  | -$4,132 | -$31,253 | $31,259 | -0.13 | 0.23 | 22% | -$36.77 | 850 | 112 | 22 | 15 | 0 | 16 min |
| 37 | NinjaBot Trend | loses money | **-6.95** | -6.64 | -7.25 |  | -$5,641 | -$42,666 | $42,666 | -0.13 | 0.31 | 28% | -$32.42 | 1,316 | 174 | 18 | 16 | 0 | 15 min |
| 38 | OrderFlox MORB V2 Optimized | loses money | **-7.45** | -7.05 | -7.85 |  | -$9,757 | -$73,794 | $73,794 | -0.13 | 0.35 | 16% | -$39.34 | 1,876 | 248 | 32 | 124 | 0 | 1 min |
| 39 | NinjaBot Range | loses money | **-7.67** | -7.23 | -8.12 |  | -$9,222 | -$69,752 | $69,789 | -0.13 | 0.31 | 36% | -$32.13 | 2,171 | 287 | 20 | 61 | 0 | 5 min |
| 40 | OrderFlox MORB V1 Optimized | loses money | **-9.66** | -8.79 | -10.52 |  | -$9,540 | -$72,157 | $72,157 | -0.13 | 0.28 | 14% | -$38.73 | 1,863 | 246 | 40 | 86 | 0 | 1 min |
| 41 | NinjaBot Impulse | loses money | **-9.86** | -9.88 | -9.84 |  | -$8,153 | -$61,667 | $61,667 | -0.13 | 0.01 | 6% | -$28.92 | 2,132 | 282 | 74 | 15 | 0 | 5 min |
| 42 | ATS Strategy 133 Optimized | loses money | **-15.05** | -14.77 | -15.33 |  | -$9,002 | -$68,087 | $68,087 | -0.13 | 0.05 | 17% | -$34.72 | 1,961 | 259 | 39 | 20 | 0 | 124 min |
| 43 | ATS Strategy 3 Enhanced Optimized | loses money | **-18.37** | -18.49 | -18.25 |  | -$13,703 | -$103,642 | $103,642 | -0.13 | 0.27 | 37% | -$31.59 | 3,281 | 434 | 14 | 42 | 0 | 135 min |
| 44 | ATS Strategy 292 (published rules) | loses money | **-21.10** | -20.96 | -21.24 |  | -$21,758 | -$164,566 | $164,566 | -0.13 | 0.12 | 10% | -$34.99 | 4,703 | 622 | 90 | 5 | 0 | 1 min |

Not ranked: ATS Strategy 1 Enhanced Optimized, ATS Strategy 120a Optimized, ATS Strategy 4 Enhanced Optimized, ATS Strategy 5 Enhanced Optimized and NinjaBot TS4 (no setting trades at least 20 times a year). ATS Strategy 182 (published rules), ATS Strategy 184 (published rules), ATS Strategy 185 (published rules) and ATS Strategy 287 (published rules) (every setting closed trades outside the trading hours of its day, so no run counts). OrderFlox MORB V1 and OrderFlox MORB V2 (corn stops trading between the entry time and the closing time of this version, so it cannot run as written).

**Reading the columns.** All dollar amounts are US dollars for one contract, after fees and slippage. A year is 252 trading days.

- **Sharpe** = average daily profit divided by its daily ups and downs, for a year.
- **Largest drawdown** = the biggest fall of the running profit from an earlier high, at day ends. **Calmar** = net a year divided by it.
- **Profit factor** = all winning dollars divided by all losing dollars. **Winners** = share of trades with a profit after costs.

[OpenImpulseOptimized-ES]: https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/ES/OpenImpulseOptimized_ES_S0.cs
[OpenImpulseOptimized-FGBL]: https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/FGBL/OpenImpulseOptimized_FGBL.cs
[OpenImpulseOptimized-MES]: https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/MES/OpenImpulseOptimized_MES_S0.cs
[OpenImpulseOptimized-MNQ]: https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/MNQ/OpenImpulseOptimized_MNQ_S0.cs
[OpenImpulseOptimized-NQ]: https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/NQ/OpenImpulseOptimized_NQ_S0.cs
[OpenMORBV1-NQ]: https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/NQ/OpenMORBV1_NQ_S0.cs
[OpenMORBV1Optimized-NQ]: https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/NQ/OpenMORBV1Optimized_NQ_S0.cs
[OpenMORBV1OvernightOptimized-ES]: https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/ES/OpenMORBV1OvernightOptimized_ES_S0.cs
[OpenMORBV1OvernightOptimized-MES]: https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/MES/OpenMORBV1OvernightOptimized_MES_S0.cs
[OpenMORBV1OvernightOptimized-MNQ]: https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/MNQ/OpenMORBV1OvernightOptimized_MNQ_S0.cs
[OpenMORBV1OvernightOptimized-NQ]: https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/NQ/OpenMORBV1OvernightOptimized_NQ_S0.cs
[OpenMORBV2OvernightOptimized-ES]: https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/ES/OpenMORBV2OvernightOptimized_ES_S0.cs
[OpenMORBV2OvernightOptimized-MES]: https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/MES/OpenMORBV2OvernightOptimized_MES_S0.cs
[OpenMORBV2OvernightOptimized-MNQ]: https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/MNQ/OpenMORBV2OvernightOptimized_MNQ_S0.cs
[OpenMORBV2OvernightOptimized-NQ]: https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/NQ/OpenMORBV2OvernightOptimized_NQ_S0.cs
[OpenMomentum-ES]: https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/ES/OpenMomentum_ES_S0.cs
[OpenMomentum-MNQ]: https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/MNQ/OpenMomentum_MNQ_S0.cs
[OpenMomentum-NQ]: https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/NQ/OpenMomentum_NQ_S0.cs
[OpenMomentumOptimized-MNQ]: https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/MNQ/OpenMomentumOptimized_MNQ_Series_f74ec1495f76.cs
[OpenMomentumOptimized-NQ]: https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/NQ/OpenMomentumOptimized_NQ_S0.cs
[OpenPressureFlow-CL]: https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/CL/OpenPressureFlow_CL.cs
[OpenPressureFlow-ES]: https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/ES/OpenPressureFlow_ES_S0.cs
[OpenPressureFlow-FESX]: https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/FESX/OpenPressureFlow_FESX_S0.cs
[OpenPressureFlow-MES]: https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/MES/OpenPressureFlow_MES_S0.cs
[OpenPressureFlow-MNQ]: https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/MNQ/OpenPressureFlow_MNQ_S0.cs
[OpenPressureFlow-NG]: https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/NG/OpenPressureFlow_NG.cs
[OpenPressureFlow-NQ]: https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/NQ/OpenPressureFlow_NQ_S0.cs
[OpenPressureFlow-TN]: https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/TN/OpenPressureFlow_TN.cs
[OpenPressureFlowOptimized-CL]: https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/CL/OpenPressureFlowOptimized_CL_S0.cs
[OpenPressureFlowOptimized-ES]: https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/ES/OpenPressureFlowOptimized_ES.cs
[OpenPressureFlowOptimized-MES]: https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/MES/OpenPressureFlowOptimized_MES.cs
[OpenPressureFlowOptimized-MNQ]: https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/MNQ/OpenPressureFlowOptimized_MNQ_S0.cs
[OpenPressureFlowOptimized-NQ]: https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/NQ/OpenPressureFlowOptimized_NQ_S0.cs
[OpenRangeOptimized-MNQ]: https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/MNQ/OpenRangeOptimized_MNQ_S0.cs
[OpenRangeOptimized-NQ]: https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/NQ/OpenRangeOptimized_NQ_S0.cs
[OpenTS4-MNQ]: https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/MNQ/OpenTS4_MNQ_S0.cs
[OpenTS4-NQ]: https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/NQ/OpenTS4_NQ_S0.cs
[OpenTS4Optimized-MNQ]: https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/MNQ/OpenTS4Optimized_MNQ_S0.cs
[OpenTS4Optimized-NQ]: https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/NQ/OpenTS4Optimized_NQ_S0.cs
[OpenTS4OptimizedHoldLimited-MNQ]: https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/MNQ/OpenTS4OptimizedHoldLimited_MNQ_S0.cs
[OpenTS4OptimizedHoldLimited-NQ]: https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/NQ/OpenTS4OptimizedHoldLimited_NQ_S0.cs
[OpenTrend-MNQ]: https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/MNQ/OpenTrend_MNQ_S0.cs
[OpenTrend-NQ]: https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/NQ/OpenTrend_NQ_S0.cs
[OpenTrendOptimized-MNQ]: https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/MNQ/OpenTrendOptimized_MNQ_S0.cs
[OpenTrendOptimized-NQ]: https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/NQ/OpenTrendOptimized_NQ_S0.cs
[OpenVBreak1-ES]: https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/ES/OpenVBreak1_ES_S0.cs
[OpenVBreak1-MES]: https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/MES/OpenVBreak1_MES_S0.cs
[OpenVBreak1-MNQ]: https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/MNQ/OpenVBreak1_MNQ_S0.cs
[OpenVBreak1-NG]: https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/NG/OpenVBreak1_NG_S0.cs
[OpenVBreak1-NQ]: https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/NQ/OpenVBreak1_NQ_S0.cs
[OpenVBreak1Optimized-ES]: https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/ES/OpenVBreak1Optimized_ES_S0.cs
[OpenVBreak1Optimized-MES]: https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/MES/OpenVBreak1Optimized_MES_S0.cs
[OpenVBreak1Optimized-MNQ]: https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/MNQ/OpenVBreak1Optimized_MNQ_S0.cs
[OpenVBreak1Optimized-NQ]: https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/NQ/OpenVBreak1Optimized_NQ_S0.cs
[OpenVBreak2-MNQ]: https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/MNQ/OpenVBreak2_MNQ_S0.cs
[OpenVBreak2-NQ]: https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/NQ/OpenVBreak2_NQ_S0.cs
[OpenVBreak2Optimized-ES]: https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/ES/OpenVBreak2Optimized_ES_S0.cs
[OpenVBreak2Optimized-MES]: https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/MES/OpenVBreak2Optimized_MES_S0.cs
[OpenVBreak2Optimized-MNQ]: https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/MNQ/OpenVBreak2Optimized_MNQ_S0.cs
[OpenVBreak2Optimized-NQ]: https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/NQ/OpenVBreak2Optimized_NQ_S0.cs
[OpenVORB-ES]: https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/ES/OpenVORB_ES_S0.cs
[OpenVORB-MES]: https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/MES/OpenVORB_MES_S0.cs
[OpenVORB-MNQ]: https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/MNQ/OpenVORB_MNQ_S0.cs
[OpenVORB-NQ]: https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/NQ/OpenVORB_NQ.cs
[OpenVORBOptimized-ES]: https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/ES/OpenVORBOptimized_ES_S0.cs
[OpenVORBOptimized-MES]: https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/MES/OpenVORBOptimized_MES_S0.cs
[OpenVORBOptimized-MNQ]: https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/MNQ/OpenVORBOptimized_MNQ.cs
[OpenVORBOptimized-NQ]: https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/NQ/OpenVORBOptimized_NQ.cs
[OpenVolatilityOptimized-ES]: https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/ES/OpenVolatilityOptimized_ES_S0.cs
[OpenVolatilityOptimized-MNQ]: https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/MNQ/OpenVolatilityOptimized_MNQ_S0.cs
[OpenVolatilityOptimized-NQ]: https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/NQ/OpenVolatilityOptimized_NQ_S0.cs
[OpenVolatilityOptimizedHoldLimited-NQ]: https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/NQ/OpenVolatilityOptimizedHoldLimited_NQ_S0.cs
[Strategy101v2Optimized-FGBM]: independent-strategies/per-future/FGBM/Strategy101v2Optimized_FGBM.cs
[Strategy101v2Optimized-FGBS]: independent-strategies/per-future/FGBS/Strategy101v2Optimized_FGBS.cs
[Strategy101v2Optimized-ZC]: independent-strategies/per-future/ZC/Strategy101v2Optimized_ZC.cs
[Strategy101v2Optimized-ZT]: independent-strategies/per-future/ZT/Strategy101v2Optimized_ZT.cs
[Strategy112Optimized-ES]: independent-strategies/per-future/ES/Strategy112Optimized_ES_S0.cs
[Strategy112Optimized-NQ]: independent-strategies/per-future/NQ/Strategy112Optimized_NQ_S0.cs
[Strategy112Optimized-ZQ]: independent-strategies/per-future/ZQ/Strategy112Optimized_ZQ.cs
[Strategy115Optimized-ES]: independent-strategies/per-future/ES/Strategy115Optimized_ES_S0.cs
[Strategy115Optimized-MES]: independent-strategies/per-future/MES/Strategy115Optimized_MES_S0.cs
[Strategy115Optimized-MNQ]: independent-strategies/per-future/MNQ/Strategy115Optimized_MNQ_S0.cs
[Strategy115Optimized-NG]: independent-strategies/per-future/NG/Strategy115Optimized_NG_S0.cs
[Strategy115Optimized-NQ]: independent-strategies/per-future/NQ/Strategy115Optimized_NQ_S0.cs
[Strategy120aEnhOptimized-MNQ]: independent-strategies/per-future/MNQ/Strategy120aEnhOptimized_MNQ_S0.cs
[Strategy120aEnhOptimized-NQ]: independent-strategies/per-future/NQ/Strategy120aEnhOptimized_NQ_S0.cs
[Strategy120aOptimized-ES]: independent-strategies/per-future/ES/Strategy120aOptimized_ES_S0.cs
[Strategy120aOptimized-MES]: independent-strategies/per-future/MES/Strategy120aOptimized_MES_S0.cs
[Strategy120aOptimized-MNQ]: independent-strategies/per-future/MNQ/Strategy120aOptimized_MNQ_S0.cs
[Strategy120aOptimized-NQ]: independent-strategies/per-future/NQ/Strategy120aOptimized_NQ_S0.cs
[Strategy120bOptimized-ES]: independent-strategies/per-future/ES/Strategy120bOptimized_ES_S0.cs
[Strategy130Optimized-ES]: independent-strategies/per-future/ES/Strategy130Optimized_ES_S0.cs
[Strategy130Optimized-MNQ]: independent-strategies/per-future/MNQ/Strategy130Optimized_MNQ_S0.cs
[Strategy130Optimized-NQ]: independent-strategies/per-future/NQ/Strategy130Optimized_NQ_S0.cs
[Strategy131Optimized-MNQ]: independent-strategies/per-future/MNQ/Strategy131Optimized_MNQ_S0.cs
[Strategy131Optimized-NQ]: independent-strategies/per-future/NQ/Strategy131Optimized_NQ_S0.cs
[Strategy134Optimized-CL]: independent-strategies/per-future/CL/Strategy134Optimized_CL_S0.cs
[Strategy134Optimized-ES]: independent-strategies/per-future/ES/Strategy134Optimized_ES_S0.cs
[Strategy134Optimized-MNQ]: independent-strategies/per-future/MNQ/Strategy134Optimized_MNQ_S0.cs
[Strategy134Optimized-NG]: independent-strategies/per-future/NG/Strategy134Optimized_NG_S0.cs
[Strategy134Optimized-NQ]: independent-strategies/per-future/NQ/Strategy134Optimized_NQ_S0.cs
[Strategy134Optimized-ZF]: independent-strategies/per-future/ZF/Strategy134Optimized_ZF.cs
[Strategy159Optimized-MNQ]: independent-strategies/per-future/MNQ/Strategy159Optimized_MNQ_S0.cs
[Strategy159Optimized-NQ]: independent-strategies/per-future/NQ/Strategy159Optimized_NQ_S0.cs
[Strategy182PortfolioAcceleration-CL]: independent-strategies/per-future/CL/Strategy182PortfolioAcceleration_CL.cs
[Strategy184PortfolioMomentum8-MNQ]: independent-strategies/per-future/MNQ/Strategy184PortfolioMomentum8_MNQ.cs
[Strategy184PortfolioMomentum8-NQ]: independent-strategies/per-future/NQ/Strategy184PortfolioMomentum8_NQ.cs
[Strategy1EnhancedOptimized-ES]: independent-strategies/per-future/ES/Strategy1EnhancedOptimized_ES_S0.cs
[Strategy1EnhancedOptimized-MNQ]: independent-strategies/per-future/MNQ/Strategy1EnhancedOptimized_MNQ_S0.cs
[Strategy1EnhancedOptimized-NQ]: independent-strategies/per-future/NQ/Strategy1EnhancedOptimized_NQ_S0.cs
[Strategy210AOptimized-MNQ]: independent-strategies/per-future/MNQ/Strategy210AOptimized_MNQ_S0.cs
[Strategy210AOptimized-NG]: independent-strategies/per-future/NG/Strategy210AOptimized_NG_S0.cs
[Strategy210AOptimized-NQ]: independent-strategies/per-future/NQ/Strategy210AOptimized_NQ_S0.cs
[Strategy210BOptimized-MNQ]: independent-strategies/per-future/MNQ/Strategy210BOptimized_MNQ_S0.cs
[Strategy210BOptimized-NG]: independent-strategies/per-future/NG/Strategy210BOptimized_NG_S0.cs
[Strategy210BOptimized-NQ]: independent-strategies/per-future/NQ/Strategy210BOptimized_NQ_S0.cs
[Strategy223WednesdayShort-UB]: independent-strategies/per-future/UB/Strategy223WednesdayShort_UB.cs
[Strategy2EnhancedOptimized-ES]: independent-strategies/per-future/ES/Strategy2EnhancedOptimized_ES_S0.cs
[Strategy2EnhancedOptimized-MES]: independent-strategies/per-future/MES/Strategy2EnhancedOptimized_MES_S0.cs
[Strategy2EnhancedOptimized-MNQ]: independent-strategies/per-future/MNQ/Strategy2EnhancedOptimized_MNQ_S0.cs
[Strategy2EnhancedOptimized-NQ]: independent-strategies/per-future/NQ/Strategy2EnhancedOptimized_NQ_S0.cs
[Strategy3EnhJulyOptimized-ES]: independent-strategies/per-future/ES/Strategy3EnhJulyOptimized_ES_S0.cs
[Strategy3EnhJulyOptimized-MES]: independent-strategies/per-future/MES/Strategy3EnhJulyOptimized_MES_S0.cs
[Strategy3EnhJulyOptimized-MNQ]: independent-strategies/per-future/MNQ/Strategy3EnhJulyOptimized_MNQ_S0.cs
[Strategy3EnhJulyOptimized-NQ]: independent-strategies/per-future/NQ/Strategy3EnhJulyOptimized_NQ_S0.cs
[Strategy4455Optimized-NQ]: independent-strategies/per-future/NQ/Strategy4455Optimized_NQ_S0.cs
[Strategy4EnhancedOptimized-MNQ]: independent-strategies/per-future/MNQ/Strategy4EnhancedOptimized_MNQ_S0.cs
[Strategy4EnhancedOptimized-NQ]: independent-strategies/per-future/NQ/Strategy4EnhancedOptimized_NQ_S0.cs
[Strategy4EnhancedOptimized-ZB]: independent-strategies/per-future/ZB/Strategy4EnhancedOptimized_ZB.cs
[Strategy4EnhancedOptimized-ZN]: independent-strategies/per-future/ZN/Strategy4EnhancedOptimized_ZN.cs
[Strategy5EnhancedOptimized-ES]: independent-strategies/per-future/ES/Strategy5EnhancedOptimized_ES_S0.cs
[Strategy5EnhancedOptimized-MES]: independent-strategies/per-future/MES/Strategy5EnhancedOptimized_MES_S0.cs
