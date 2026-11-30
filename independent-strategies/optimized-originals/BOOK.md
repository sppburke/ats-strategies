# The optimized ATS strategies as one book

Written 2026-11-30 07:31 Central by the study's generator (`book_page.py`). Every delivered Optimized version (the author's open-source classes and the open-source replicas of the
keyed strategies) decided so far, held side by side at sizes the study's cost model computes. It answers one question: how much capital could the set carry, in the model.

How to read it:

- *Size* is the number of contracts up to which the cost model (fees, half-spread, market impact; not measurements of real fills) keeps 90% or two thirds of the one-contract Sharpe ratio.
- *Capital* is the account size at which the daily standard deviation of the position or of the whole book is 0.5% of it. It is a historical volatility equivalent, not a margin or a tested account size. The
  book's capital is smaller than the sum of the single ones because the strategies' days are nearly uncorrelated; its Sharpe ratio is higher for the same reason.
- A market on which the delivered settings do not pay at one contract is left out: that screen, like the settings themselves, uses the whole history (hindsight). Net results are after the modeled costs at
  that size, per session day, idle days included.
- **What it does not show.** The settings were chosen on the same history (2019-01-02 to 2026-11-13; MNQ from 2019-05-06, MES from 2021-12-01), so the figures are not out-of-sample. Most of the
  result falls in 2024 to 2026 (the tables give both periods). Most sizes exceed the model's own participation limit (at most 10% of the entries and of the market and stop exits larger than a share of the
  minute's forecast volume): the rows about that limit show what is left inside it (one takes for every class-market the smaller of the limit's size and its most profitable size, one cuts the two-thirds sizes to the limit). Orders of several classes in the same minute, or a reversal's two orders, are
  priced separately; working larger orders over several minutes would mean other fills and another result. Margin is not modeled. The mini book and the micro book are alternatives: they trade the same
  two indices by the same rules (a class that reads volume can take other trades on a micro than on its mini). A size of 150 is the largest the model searched: such a position keeps its share of the Sharpe ratio there. Nothing here is advice.

## NQ and ES

| Size rule | Class-markets | Sum of the single capitals | Book: net a day | Sharpe | Before 2024: net a day (Sharpe) | Since 2024: net a day (Sharpe) | Book: capital at 0.5% a day | Largest drawdown | Mean (largest) correlation of days | Most contracts at one moment, long plus short |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 90% of the Sharpe ratio kept | 36 | $37,387,134 | $10,116 | 1.97 | $4,404 (1.20) | $20,047 (2.89) | $16,279,779 | $1,150,637 | 0.10 (0.76) | NQ 50 (net 50), ES 63 (net 58) |
| two thirds kept | 36 | $194,064,925 | $40,527 | 1.45 | $12,299 (0.60) | $89,613 (2.39) | $88,786,155 | $7,837,793 | 0.10 (0.76) | NQ 276 (net 276), ES 352 (net 334) |
| within the participation limit, each class-market at the smaller of its limit size and its most profitable size | 9 | $4,693,777 | $646 | 0.84 | $65 (0.11) | $1,656 (1.70) | $2,432,415 | $262,639 | 0.05 (0.49) | NQ 7 (net 7), ES 20 (net 19) |
| two thirds kept, cut to the participation limit | 9 | $4,034,154 | $631 | 0.97 | $62 (0.12) | $1,622 (1.93) | $2,064,526 | $195,760 | 0.05 (0.49) | NQ 7 (net 7), ES 13 (net 12) |
| within the participation limit, the best tested candidate of each class and market for that size | 15 | $12,518,633 | $2,047 | 0.79 | $963 (0.43) | $3,933 (1.26) | $8,224,863 | $934,087 | 0.06 (0.68) | NQ 13 (net 13), ES 33 (net 33) |

The last row takes, for every class and market, the candidate of the final comparison that nets most a day at the smaller of the limit's size and its most profitable size (named on the class's page with its settings): keyed 115 NQ `s2c` (delivered: `s1`) 4 contracts, $923 a day; keyed 115 ES `s2c` (delivered: `s1`) 16 contracts, $593 a day; keyed 159 NQ `s2c` 4 contracts, $149 a day; keyed 134 NQ `s1c` 3 contracts, $106 a day; AutoStrategy93 ES `s2` (delivered: `s1`) 1 contract, $72 a day; keyed 134 ES `s1c` 12 contracts, $56 a day; Strategy32 ES `s1b` (delivered: `reference`) 2 contracts, $41 a day; keyed 5 Enhanced ES `s1b` 1 contract, $27 a day; Strategy40 ES `s1` (delivered: `s1b`) 1 contract, $27 a day; keyed 159 ES `s1` (delivered: `s2c`) 3 contracts, $23 a day; CHAuthorityVWAP_Simple_Fixed ES `s2a` 1 contract, $11 a day; CHAuthorityVWAP_Simple_Fixed NQ `s1c` (delivered: `s2a`) 2 contracts, $11 a day; keyed 2 Enhanced ES `s1b` 3 contracts, $5 a day; keyed 5 Enhanced NQ `s1c` (delivered: `s1b`) 1 contract, $2 a day; and 1 smaller ones.

**Towards 50 million dollars.** The book at sizes between the two rules (geometric steps from the 90% size to the two-thirds size of every class-market):

| Sizes | Capital at 0.5% a day | Net a day | a year, % of that capital | Sharpe | Net a day since 2024 | Sharpe since 2024 | Largest drawdown, % of the capital |
|---|---:|---:|---:|---:|---:|---:|---:|
| 90% rule | $16,279,779 | $10,116 | 15.7% | 1.97 | $20,047 | 2.89 | 7.1% |
| a quarter of the way | $22,738,839 | $13,436 | 14.9% | 1.88 | $27,078 | 2.81 | 8.0% |
| half way | $35,601,445 | $19,898 | 14.1% | 1.77 | $40,987 | 2.72 | 8.1% |
| three quarters | $55,863,550 | $28,651 | 12.9% | 1.63 | $60,668 | 2.57 | 8.5% |
| two-thirds rule | $88,786,155 | $40,527 | 11.5% | 1.45 | $89,613 | 2.39 | 8.8% |

The book reaches 50 million at the sizes "three quarters" (and passes it between "half way" and "three quarters").

**Only where the evidence is strongest** (the class-markets of the author's classes whose walk-forward score in the first search and whose mean score over five neighbouring bar lengths are both at least 0.5, listed in the [README](README.md); chosen with those tests in view, so these figures are still in sample): AutoStrategy77 ES, AutoStrategy77 NQ, CHAuthorityVWAP_Simple_Fixed ES, Strategy1 NQ, Strategy13 NQ, Strategy3 NQ, Strategy40 NQ, Strategy57 ES, Strategy57 NQ.

| Sizes | Class-markets | Capital at 0.5% a day | Net a day | a year, % of that capital | Sharpe | Net a day since 2024 | Sharpe since 2024 | Largest drawdown, % of the capital |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 90% rule | 9 | $10,719,509 | $4,785 | 11.2% | 1.42 | $9,362 | 2.08 | 9.3% |
| a quarter of the way | 9 | $15,988,934 | $6,708 | 10.6% | 1.33 | $13,262 | 1.99 | 10.1% |
| half way | 9 | $24,946,999 | $9,748 | 9.8% | 1.24 | $19,639 | 1.89 | 10.6% |
| three quarters | 9 | $39,591,900 | $14,372 | 9.1% | 1.15 | $29,449 | 1.78 | 10.7% |
| two-thirds rule | 9 | $62,851,539 | $20,403 | 8.2% | 1.03 | $42,868 | 1.64 | 11.2% |

| Strategy | Market | Sharpe at one contract | Size (90%) | Net a day | Capital | Size (two thirds) | Net a day | Capital |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| AutoStrategy77 | ES | 1.26 | 27 | $1,922 | $5,386,389 | 150+ | $8,637 | $29,781,071 |
| AutoStrategy77 | NQ | 1.09 | 12 | $1,375 | $4,429,146 | 84 | $7,082 | $30,809,232 |
| Strategy66a | ES | 0.86 | 12 | $554 | $2,264,649 | 89 | $3,029 | $16,749,400 |
| Strategy66a | NQ | 0.92 | 7 | $584 | $2,234,785 | 44 | $2,709 | $14,037,695 |
| Strategy28 | NQ | 0.95 | 4 | $562 | $2,060,467 | 22 | $2,268 | $11,338,861 |
| keyed 115 | NQ | 1.47 | 2 | $549 | $1,265,336 | 10 | $1,984 | $6,365,609 |
| AutoStrategy93 | ES | 1.01 | 7 | $372 | $1,291,359 | 39 | $1,515 | $7,126,862 |
| Strategy40 | NQ | 0.82 | 4 | $315 | $1,322,525 | 25 | $1,414 | $8,145,758 |
| Strategy1 | NQ | 0.93 | 3 | $455 | $1,715,824 | 12 | $1,367 | $6,885,818 |
| Strategy32 | NQ | 0.82 | 4 | $288 | $1,222,387 | 24 | $1,257 | $7,320,013 |
| AutoStrategy93 | NQ | 1.10 | 3 | $347 | $1,085,330 | 14 | $1,200 | $5,066,534 |
| AutoStrategy98 | NQ | 0.94 | 4 | $230 | $848,067 | 25 | $1,046 | $5,288,703 |
| Strategy60 | NQ | 1.14 | 2 | $391 | $1,199,413 | 6 | $880 | $3,604,821 |
| Strategy13 | NQ | 0.75 | 2 | $323 | $1,498,550 | 7 | $827 | $5,264,037 |
| Strategy31 | NQ | 1.03 | 1 | $195 | $603,844 | 4 | $557 | $2,420,606 |
| Strategy57 | NQ | 0.98 | 3 | $151 | $531,185 | 15 | $550 | $2,639,026 |
| CHAuthorityVWAP_Simple_Fixed | NQ | 0.98 | 3 | $166 | $589,265 | 13 | $536 | $2,541,309 |
| AutoStrategy98 | ES | 0.67 | 5 | $107 | $551,850 | 30 | $470 | $3,312,623 |
| keyed 210A | NQ | 0.74 | 2 | $175 | $819,059 | 7 | $449 | $2,873,073 |
| Strategy3 | NQ | 0.74 | 1 | $203 | $873,820 | 3 | $423 | $2,629,374 |
| keyed 115 | ES | 0.71 | 2 | $147 | $717,986 | 7 | $387 | $2,519,719 |
| keyed 210B | NQ | 0.68 | 1 | $112 | $526,711 | 5 | $385 | $2,641,895 |
| Strategy60 | ES | 0.71 | 2 | $137 | $666,066 | 6 | $316 | $2,000,521 |
| keyed 134 | NQ | 0.59 | 2 | $76 | $442,660 | 7 | $194 | $1,550,161 |
| Strategy40 | ES | 0.40 | 2 | $47 | $391,486 | 11 | $183 | $2,149,358 |
| Strategy13 | ES | 0.37 | 1 | $49 | $414,044 | 5 | $167 | $2,075,866 |
| keyed 2 Enhanced | NQ | 1.21 | 2 | $46 | $129,542 | 9 | $150 | $584,386 |
| keyed 159 | NQ | 0.69 | 1 | $53 | $240,742 | 4 | $149 | $954,702 |
| keyed 5 Enhanced | ES | 0.53 | 2 | $50 | $321,092 | 7 | $128 | $1,124,209 |
| Strategy3 | ES | 0.31 | 1 | $46 | $469,624 | 2 | $67 | $940,380 |
| CHAuthorityVWAP_Simple_Fixed | ES | 0.34 | 2 | $20 | $204,728 | 7 | $52 | $715,804 |
| Strategy57 | ES | 0.42 | 2 | $20 | $162,553 | 7 | $51 | $567,667 |
| keyed 134 | ES | 0.33 | 2 | $20 | $208,285 | 6 | $43 | $624,926 |
| Strategy32 | ES | 0.19 | 2 | $19 | $341,062 | 6 | $42 | $1,023,183 |
| Strategy31 | ES | 0.07 | 1 | $7 | $322,962 | 1 | $7 | $322,962 |
| keyed 2 Enhanced | ES | 0.25 | 1 | $3 | $34,343 | 2 | $4 | $68,765 |

## MNQ and MES

| Size rule | Class-markets | Sum of the single capitals | Book: net a day | Sharpe | Before 2024: net a day (Sharpe) | Since 2024: net a day (Sharpe) | Book: capital at 0.5% a day | Largest drawdown | Mean (largest) correlation of days | Most contracts at one moment, long plus short |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 90% of the Sharpe ratio kept | 34 | $3,596,549 | $843 | 1.76 | $289 (0.95) | $1,741 (2.60) | $1,522,002 | $104,848 | 0.10 (0.75) | MNQ 55 (net 55), MES 42 (net 41) |
| two thirds kept | 34 | $20,414,521 | $3,676 | 1.24 | $589 (0.30) | $8,682 (2.12) | $9,408,182 | $856,530 | 0.10 (0.75) | MNQ 329 (net 329), MES 261 (net 254) |
| within the participation limit, each class-market at the smaller of its limit size and its most profitable size | 5 | $138,523 | $16 | 0.67 | −$0 (-0.02) | $42 (1.32) | $75,403 | $8,386 | 0.09 (0.50) | MNQ 3 (net 3), MES 4 (net 4) |
| two thirds kept, cut to the participation limit | 5 | $126,807 | $16 | 0.70 | −$0 (-0.01) | $42 (1.37) | $71,904 | $8,314 | 0.09 (0.50) | MNQ 3 (net 3), MES 3 (net 3) |
| within the participation limit, the best tested candidate of each class and market for that size | 11 | $491,182 | $76 | 0.92 | $13 (0.21) | $180 (1.62) | $264,677 | $31,250 | 0.08 (0.81) | MNQ 7 (net 7), MES 12 (net 12) |

The last row takes, for every class and market, the candidate of the final comparison that nets most a day at the smaller of the limit's size and its most profitable size (named on the class's page with its settings): keyed 115 MNQ `s2c` (delivered: `s1`) 2 contracts, $49 a day; keyed 115 MES `s1c` (delivered: `s1`) 7 contracts, $17 a day; keyed 159 MNQ `s2c` 2 contracts, $9 a day; keyed 134 MNQ `s1c` 1 contract, $4 a day; CHAuthorityVWAP_Simple_Fixed MES `s2` (delivered: `s2a`) 1 contract, $2 a day; CHAuthorityVWAP_Simple_Fixed MNQ `s1c` (delivered: `s2a`) 2 contracts, $1 a day; keyed 159 MES `s1b` (delivered: `s2c`) 5 contracts, $1 a day; keyed 5 Enhanced MES `s1c` (delivered: `s1b`) 2 contracts, $1 a day; keyed 134 MES `s1c` 2 contracts, $0 a day; keyed 5 Enhanced MNQ `s1c` (delivered: `s1b`) 1 contract, $0 a day; keyed 2 Enhanced MES `s1b` 1 contract, $0 a day.

The micro contracts start later than the minis: the table counts a day before a market's first data, and a day its data lack, as no result. On the days both micro markets have data (from 2021-12-01):

| Size rule | Days | Net a day | Sharpe | Capital at 0.5% a day |
|---|---:|---:|---:|---:|
| 90% of the Sharpe ratio kept | 1,274 | $1,165 | 2.05 | $1,805,578 |
| two thirds kept | 1,274 | $5,368 | 1.53 | $11,136,483 |

| Strategy | Market | Sharpe at one contract | Size (90%) | Net a day | Capital | Size (two thirds) | Net a day | Capital |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| AutoStrategy77 | MNQ | 1.02 | 15 | $164 | $563,418 | 118 | $948 | $4,415,462 |
| AutoStrategy77 | MES | 1.39 | 16 | $143 | $360,107 | 124 | $814 | $2,777,352 |
| Strategy40 | MNQ | 0.87 | 8 | $69 | $278,384 | 49 | $308 | $1,681,476 |
| AutoStrategy93 | MNQ | 1.17 | 4 | $49 | $146,287 | 25 | $229 | $922,158 |
| keyed 115 | MNQ | 1.39 | 2 | $53 | $129,326 | 10 | $194 | $649,987 |
| Strategy66a | MNQ | 0.76 | 6 | $43 | $199,477 | 36 | $191 | $1,198,952 |
| Strategy1 | MNQ | 0.90 | 3 | $47 | $181,087 | 15 | $173 | $908,370 |
| AutoStrategy98 | MNQ | 1.03 | 6 | $37 | $125,744 | 36 | $165 | $753,364 |
| Strategy66a | MES | 0.78 | 7 | $34 | $152,914 | 45 | $161 | $981,032 |
| Strategy32 | MNQ | 0.65 | 5 | $36 | $191,974 | 30 | $158 | $1,149,438 |
| AutoStrategy93 | MES | 1.05 | 5 | $29 | $97,421 | 28 | $121 | $544,113 |
| Strategy60 | MNQ | 1.13 | 2 | $40 | $122,743 | 7 | $107 | $430,446 |
| Strategy13 | MNQ | 0.64 | 2 | $28 | $152,546 | 7 | $72 | $535,529 |
| AutoStrategy98 | MES | 0.87 | 5 | $15 | $59,515 | 29 | $63 | $345,763 |
| CHAuthorityVWAP_Simple_Fixed | MNQ | 0.79 | 3 | $13 | $59,525 | 13 | $43 | $257,015 |
| Strategy28 | MES | 0.61 | 3 | $15 | $83,252 | 12 | $43 | $332,928 |
| Strategy3 | MNQ | 0.68 | 1 | $19 | $89,063 | 3 | $42 | $267,804 |
| Strategy31 | MNQ | 0.78 | 1 | $15 | $61,667 | 4 | $42 | $247,188 |
| Strategy40 | MES | 0.67 | 3 | $12 | $64,577 | 13 | $40 | $278,790 |
| keyed 210A | MNQ | 0.69 | 2 | $16 | $82,214 | 6 | $38 | $246,974 |
| keyed 210B | MNQ | 0.61 | 1 | $10 | $53,348 | 5 | $35 | $267,534 |
| Strategy60 | MES | 0.72 | 1 | $9 | $37,825 | 5 | $29 | $189,451 |
| Strategy57 | MNQ | 0.64 | 2 | $6 | $31,500 | 10 | $22 | $157,292 |
| Strategy32 | MES | 0.43 | 2 | $5 | $38,706 | 10 | $18 | $193,511 |
| keyed 159 | MNQ | 0.68 | 1 | $5 | $24,252 | 5 | $18 | $120,717 |
| keyed 134 | MNQ | 0.52 | 2 | $7 | $44,935 | 7 | $18 | $157,326 |
| CHAuthorityVWAP_Simple_Fixed | MES | 0.59 | 2 | $4 | $23,835 | 10 | $15 | $118,715 |
| keyed 2 Enhanced | MNQ | 0.95 | 2 | $4 | $13,236 | 7 | $9 | $46,516 |
| keyed 5 Enhanced | MES | 0.50 | 1 | $3 | $18,136 | 4 | $8 | $72,554 |
| keyed 115 | MES | 0.32 | 1 | $4 | $40,755 | 2 | $6 | $81,611 |
| Strategy13 | MES | 0.13 | 1 | $2 | $45,401 | 1 | $2 | $45,401 |
| Strategy57 | MES | 0.26 | 1 | $1 | $8,194 | 3 | $1 | $24,566 |
| keyed 134 | MES | 0.09 | 1 | $0 | $11,711 | 1 | $0 | $11,711 |
| keyed 2 Enhanced | MES | 0.11 | 1 | $0 | $3,474 | 1 | $0 | $3,474 |

## What the method earned in years it had not seen

Everything above and below uses settings chosen on the same history. This section does not: for every class the search of its first grid was repeated a year at a time, settings chosen from the earlier years of NQ and ES and read in the
following year (2021 to 2026-11-13; optimizer runs with Standard fills and approximate costs). Each class-market's daily result is divided by the market's average daily range, so that every one counts the same in every year, and the series
are added up with equal weights, one contract of each, no sizes. The author's set-ups and the final choices are read on the same days. The classes came into this folder in the order of an earlier back-test's Sharpe ratio after publication, which
flatters the author's set-ups (and, less, the walk-forward) of the first classes delivered.

| Classes | Market | Class-markets | Walk-forward: Sharpe ratio of the book (mean of the single ones) | The author's set-ups, where they are a set of the grid | Final choices (in sample) | Walk-forward book by year |
|---|---|---:|---:|---:|---:|---|
| author's classes | NQ | 14 | **1.14** (0.49) | 0.98 (0.46; 13 class-markets) | 1.93 (0.86) | 2021 2.20, 2022 0.68, 2023 0.68, 2024 1.65, 2025 1.12, 2026 0.62 |
| author's classes | ES | 14 | **−0.15** (0.02) | −0.15 (0.12; 13 class-markets) | 0.59 (0.39) | 2021 0.54, 2022 −0.39, 2023 −0.81, 2024 0.40, 2025 0.23, 2026 −0.87 |
| author's classes | NQ and ES | 28 | **0.53** (0.26) | 0.46 (0.29; 26 class-markets) | 1.35 (0.63) | 2021 1.47, 2022 0.15, 2023 −0.07, 2024 1.10, 2025 0.72, 2026 −0.13 |
| all delivered | NQ | 22 | **1.09** (0.29) | 0.58 (0.10; 20 class-markets) | 1.97 (0.71) | 2021 1.76, 2022 0.83, 2023 0.65, 2024 1.51, 2025 1.19, 2026 0.76 |
| all delivered | ES | 22 | **−0.41** (−0.30) | −0.96 (−0.51; 20 class-markets) | 0.61 (0.13) | 2021 −0.10, 2022 −0.53, 2023 −1.37, 2024 0.02, 2025 0.18, 2026 −0.67 |
| all delivered | NQ and ES | 44 | **0.36** (−0.01) | −0.19 (−0.20; 40 class-markets) | 1.38 (0.42) | 2021 0.86, 2022 0.16, 2023 −0.37, 2024 0.83, 2025 0.73, 2026 0.06 |

**Side by side.** The author's settings and the optimized ones of a class take partly different trades (mean correlation of their daily results in the walk-forward: NQ 0.33, ES 0.30). With every series scaled to the same risk, half of it in each, the walk-forward book of the author's classes has a Sharpe ratio of 1.43 on NQ (1.29 the walk-forward sets alone, 1.25 the author's set-ups alone); 0.25 on ES (0.10 the walk-forward sets alone, 0.34 the author's set-ups alone). Running both versions side by side therefore adds contracts that do not all trade at the same time; where it also adds risk-adjusted return (NQ) it is worth doing.

The step from the final choices to the walk-forward is the price of choosing with the whole history in view. On ES the walk-forward book earns nothing or loses, so the ES (and MES) figures of this folder rest on the in-sample choice far more than the NQ figures do.

## More contracts without larger orders

A class can run on neighbouring bar periods side by side, each chart with a part of the contracts: the orders then come at different minutes. Test inside the first grids of 12 classes of this folder, walk-forward (settings chosen from the earlier years of NQ and ES, read in the following year; optimizer runs, approximate costs; range-normalized Sharpe ratio, mean over classes and over NQ and ES): the chosen set alone 0.30, the chosen set on its own and on the two neighbouring bar periods of the grid, a third of the contracts each, 0.31; the chosen set and all its neighbours 0.26; five different neighbourhoods 0.27; all bar periods of the grid 0.21. Spreading over the two neighbouring bar periods costs no risk-adjusted return in this test, and it spreads the orders over three clocks; spreading further does cost some.

## With every order inside the model's volume limits

The tables above send each order at once. Here every order of the delivered versions is *worked*: released a minute at a time, never more than the model's limits allow (0.75% of a minute's volume on NQ and 1% on ES for an
order sent at once, 3% and 5% for one worked through the minute). What has not filled of an entry after the schedule's minutes is canceled; an exit continues until the position is flat and counts as late when it
is not finished in time. A size counts while no more than a tenth of its exits finish late; each position takes the last such size that keeps 90% or two thirds of its one-contract Sharpe ratio in the same replay, or
the size with the most net result a day. A worked fill is priced at the average of the minute's open, high, low and close. The classes have no setting that does this: the replay shows what an execution program that slices
orders could carry, in the model, on the same history the settings were chosen on. NQ and ES, delivered versions of the author's classes and of the keyed replicas.

| Orders worked over | Each position at the size that | Positions given a size above zero | Net a day | Sharpe | Since 2024: net a day, Sharpe | Largest drawdown | Capital at 0.5% a day | Share of $50 million |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 minute | keeps 90% of the one-contract Sharpe ratio | 32 of 44 | $3,731 | 1.73 | $7,302, 2.50 | $410,602 | $6.87 million | 14% |
| 1 minute | keeps two thirds of it | 32 of 44 | $4,782 | 1.58 | $9,834, 2.44 | $676,017 | $9.63 million | 19% |
| 1 minute | has the most net profit a day | 32 of 44 | $5,111 | 1.24 | $11,722, 2.14 | $1,052,178 | $13.14 million | 26% |
| 3 minutes | keeps 90% of the one-contract Sharpe ratio | 34 of 44 | $8,060 | 1.48 | $16,825, 2.37 | $950,229 | $17.27 million | 35% |
| 3 minutes | keeps two thirds of it | 34 of 44 | $10,510 | 1.29 | $23,745, 2.28 | $1,551,982 | $25.77 million | 52% |
| 3 minutes | has the most net profit a day | 34 of 44 | $11,203 | 1.03 | $27,258, 1.96 | $2,864,492 | $34.42 million | 69% |
| 10 minutes | keeps 90% of the one-contract Sharpe ratio | 34 of 44 | $14,871 | 1.73 | $30,008, 2.55 | $1,466,666 | $27.28 million | 55% |
| 10 minutes | keeps two thirds of it | 34 of 44 | $20,927 | 1.26 | $47,198, 2.17 | $3,267,861 | $52.63 million | 105% |
| 10 minutes | has the most net profit a day | 35 of 44 | $21,547 | 1.16 | $51,831, 2.11 | $3,512,500 | $58.83 million | 118% |

Per position, orders worked over 10 minutes (net result a day, the Sharpe ratio in brackets):

| Strategy | Market | Version | One contract | Last size with exits on time | Keeps 90% of the Sharpe | Keeps two thirds | Most net a day |
|---|---|---|---|---|---:|---:|---:|
| AutoStrategy77 | ES | `s1` | $81 (1.29; 0.2% late) | 50 (75: 16% late) | 30: $2,056 (1.17) | 50: $2,482 (1.00) | 50: $2,482 (1.00) |
| Strategy66a | ES | `s2` | $51 (0.86; 0.0% late) | 50 (75: 18% late) | 12: $547 (0.78) | 50: $1,648 (0.66) | 50: $1,648 (0.66) |
| Strategy13 | ES | `s2` | $46 (0.35; 0.1% late) | 50 (75: 18% late) | 6: $257 (0.33) | 50: $1,414 (0.24) | 50: $1,414 (0.24) |
| keyed 115 | NQ | `s1` | $257 (1.31; 0.6% late) | 6 (8 not priced) | 2: $489 (1.25) | 6: $1,174 (1.00) | 6: $1,174 (1.00) |
| Strategy60 | NQ | `s2` | $198 (1.07; 2.2% late) | 6 (8: 13% late) | 6: $1,056 (0.97) | 6: $1,056 (0.97) | 6: $1,056 (0.97) |
| Strategy31 | NQ | `s1b` | $171 (0.91; 1.9% late) | 6 (8: 13% late) | 6: $1,035 (0.96) | 6: $1,035 (0.96) | 6: $1,035 (0.96) |
| Strategy60 | ES | `s2` | $73 (0.70; 0.1% late) | 30 (40: 10% late) | 6: $396 (0.64) | 15: $786 (0.51) | 30: $1,023 (0.34) |
| Strategy3 | NQ | `s1b` | $194 (0.72; 1.9% late) | 6 (8 not priced) | 3: $524 (0.66) | 6: $1,000 (0.65) | 6: $1,000 (0.65) |
| AutoStrategy77 | NQ | `s1` | $136 (1.16; 1.1% late) | 8 (10: 17% late) | 8: $968 (1.11) | 8: $968 (1.11) | 8: $968 (1.11) |
| keyed 159 | NQ | `s2c` | $56 (0.74; 0.0% late) | 75 (100: 17% late) | 10: $460 (0.67) | 20: $718 (0.52) | 40: $887 (0.32) |
| Strategy13 | NQ | `s2` | $156 (0.68; 0.5% late) | 6 (8: 13% late) | 6: $841 (0.63) | 6: $841 (0.63) | 6: $841 (0.63) |
| Strategy40 | NQ | `s1b` | $80 (0.78; 0.0% late) | 10 (12: 13% late) | 10: $728 (0.73) | 10: $728 (0.73) | 10: $728 (0.73) |
| Strategy1 | NQ | `s1` | $133 (0.75; 0.6% late) | 6 (8: 14% late) | 6: $712 (0.70) | 6: $712 (0.70) | 6: $712 (0.70) |
| keyed 134 | NQ | `s1c` | $40 (0.58; 0.2% late) | 100 (end of the ladder) | 8: $284 (0.54) | 20: $539 (0.41) | 40: $703 (0.27) |
| Strategy32 | NQ | author's settings | $84 (0.87; 0.6% late) | 8 (10: 14% late) | 8: $639 (0.86) | 8: $639 (0.86) | 8: $639 (0.86) |
| Strategy28 | NQ | author's settings | $134 (0.85; 1.8% late) | 5 (6: 11% late) | 3: $363 (0.77) | 5: $551 (0.71) | 5: $551 (0.71) |
| Strategy40 | ES | `s1b` | $22 (0.37; 0.0% late) | 50 (75: 15% late) | 20: $423 (0.36) | 30: $531 (0.30) | 40: $550 (0.24) |
| Strategy66a | NQ | `s2` | $86 (0.88; 0.5% late) | 6 (8: 13% late) | 6: $508 (0.90) | 6: $508 (0.90) | 6: $508 (0.90) |
| keyed 210B | NQ | `s2` | $99 (0.61; 0.6% late) | 6 (8: 13% late) | 3: $273 (0.56) | 6: $461 (0.47) | 6: $461 (0.47) |
| CHAuthorityVWAP_Simple_Fixed | NQ | `s2a` | $60 (1.00; 0.6% late) | 8 (10: 15% late) | 8: $449 (0.96) | 8: $449 (0.96) | 8: $449 (0.96) |
| keyed 210A | NQ | `s2` | $93 (0.74; 0.6% late) | 6 (8: 14% late) | 3: $259 (0.70) | 6: $441 (0.60) | 6: $441 (0.60) |
| AutoStrategy93 | NQ | `s1` | $132 (1.17; 1.0% late) | 3 (4: 13% late) | 3: $379 (1.13) | 3: $379 (1.13) | 3: $379 (1.13) |
| keyed 115 | ES | `s1` | $77 (0.69; 0.0% late) | 6 (8 not priced) | 2: $148 (0.67) | 6: $329 (0.50) | 6: $329 (0.50) |
| Strategy32 | ES | author's settings | $10 (0.18; 0.0% late) | 50 (75: 14% late) | 10: $95 (0.18) | 50: $318 (0.12) | 50: $318 (0.12) |
| AutoStrategy98 | ES | `s1b` | $24 (0.70; 0.0% late) | 12 (15: 14% late) | 12: $261 (0.64) | 12: $261 (0.64) | 12: $261 (0.64) |
| CHAuthorityVWAP_Simple_Fixed | ES | `s2a` | $10 (0.32; 0.2% late) | 30 (40: 10% late) | 12: $107 (0.30) | 30: $214 (0.24) | 30: $214 (0.24) |
| AutoStrategy98 | NQ | `s1b` | $63 (0.96; 0.5% late) | 3 (4: 15% late) | 3: $184 (0.95) | 3: $184 (0.95) | 3: $184 (0.95) |
| AutoStrategy93 | ES | `s1` | $59 (1.02; 0.0% late) | 3 (4 not priced) | 3: $168 (0.96) | 3: $168 (0.96) | 3: $168 (0.96) |
| Strategy3 | ES | `s1b` | $34 (0.23; 0.2% late) | 6 (8 not priced) | 2: $64 (0.22) | 5: $114 (0.15) | 6: $131 (0.15) |
| keyed 2 Enhanced | NQ | `s1b` | $19 (0.99; 0.0% late) | 8 (10: 14% late) | 5: $82 (0.90) | 8: $112 (0.78) | 8: $112 (0.78) |
| Strategy57 | ES | `s2` | $11 (0.41; 0.6% late) | 10 (12: 11% late) | 4: $38 (0.38) | 10: $79 (0.32) | 10: $79 (0.32) |
| Strategy57 | NQ | `s2` | $50 (0.92; 8.3% late) | 1 (2: 10% late) | 1: $50 (0.92) | 1: $50 (0.92) | 1: $50 (0.92) |
| keyed 134 | ES | `s1c` | $12 (0.35; 0.0% late) | 100 (end of the ladder) | 2: $22 (0.33) | 4: $33 (0.25) | 6: $42 (0.22) |
| keyed 2 Enhanced | ES | `s1b` | $2 (0.22; 0.0% late) | 50 (75: 26% late) | 3: $7 (0.21) | 4: $7 (0.18) | 4: $7 (0.18) |
| Strategy31 | ES | `s1b` | −$0 (-0.00; 0.0% late) | 30 (40: 12% late) | none | none | 2: $4 (0.02) |
| Strategy1 | ES | `s1` | −$25 (-0.26; 0.1% late) | 8 (10 not priced) | none | none | none |
| Strategy28 | ES | author's settings | −$24 (-0.31; 0.2% late) | 50 (75: 23% late) | none | none | none |
| keyed 159 | ES | `s2c` | −$17 (-0.45; 0.0% late) | 100 (end of the ladder) | none | none | none |
| keyed 210A | ES | `s2` | −$8 (-0.12; 0.0% late) | 50 (75: 26% late) | none | none | none |
| keyed 5 Enhanced | NQ | `s1b` | not priced | none (1 not priced) | none | none | none |
| keyed 5 Enhanced | ES | `s1b` | not priced | none (1 not priced) | none | none | none |
| keyed 210B | ES | `s2` | −$8 (-0.09; 0.0% late) | 50 (75: 23% late) | none | none | none |
| keyed 130 | NQ | `s1b` | −$3 (-0.16; 0.4% late) | 10 (12: 14% late) | none | none | none |
| keyed 130 | ES | `s1b` | −$6 (-0.58; 0.0% late) | 50 (75: 33% late) | none | none | none |

The single pages of the author's classes (linked from the [README](README.md) and the [catalogue](../CATALOGUE.md)) give, for every class and market, these sizes with the result at each and the share of orders above the participation limit at one contract.
