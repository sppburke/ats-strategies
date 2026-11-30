# The optimized ATS strategies as one book

Written 2026-11-29 23:06 Central by the study's generator (`book_page.py`). Every delivered Optimized version (the author's open-source classes and the open-source replicas of the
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
| 90% of the Sharpe ratio kept | 32 | $34,584,073 | $9,507 | 2.00 | $4,251 (1.24) | $18,645 (2.92) | $15,091,884 | $1,075,758 | 0.09 (0.76) | NQ 45 (net 45), ES 60 (net 57) |
| two thirds kept | 32 | $180,060,880 | $38,243 | 1.46 | $12,203 (0.63) | $83,525 (2.40) | $82,963,217 | $7,250,636 | 0.09 (0.76) | NQ 257 (net 247), ES 335 (net 328) |
| within the participation limit, each class-market at the smaller of its limit size and its most profitable size | 8 | $4,496,252 | $599 | 0.79 | $49 (0.08) | $1,555 (1.62) | $2,399,004 | $263,834 | 0.05 (0.49) | NQ 7 (net 7), ES 20 (net 19) |
| two thirds kept, cut to the participation limit | 8 | $3,836,629 | $584 | 0.92 | $45 (0.09) | $1,522 (1.84) | $2,024,451 | $221,774 | 0.05 (0.49) | NQ 7 (net 7), ES 13 (net 12) |
| within the participation limit, the best tested candidate of each class and market for that size | 13 | $12,181,956 | $1,997 | 0.78 | $962 (0.43) | $3,795 (1.23) | $8,165,649 | $934,430 | 0.06 (0.68) | NQ 13 (net 13), ES 33 (net 32) |

The last row takes, for every class and market, the candidate of the final comparison that nets most a day at the smaller of the limit's size and its most profitable size (named on the class's page with its settings): keyed 115 NQ `s2c` (delivered: `s1`) 4 contracts, $923 a day; keyed 115 ES `s2c` (delivered: `s1`) 16 contracts, $593 a day; keyed 159 NQ `s2c` 4 contracts, $149 a day; keyed 134 NQ `s1c` 3 contracts, $106 a day; AutoStrategy93 ES `s2` (delivered: `s1`) 1 contract, $72 a day; keyed 134 ES `s1c` 12 contracts, $56 a day; Strategy32 ES `s1b` (delivered: `reference`) 2 contracts, $41 a day; keyed 159 ES `s1` (delivered: `s2c`) 3 contracts, $23 a day; CHAuthorityVWAP_Simple_Fixed ES `s2a` 1 contract, $11 a day; CHAuthorityVWAP_Simple_Fixed NQ `s1c` (delivered: `s2a`) 2 contracts, $11 a day; keyed 2 Enhanced ES `s1b` 3 contracts, $5 a day; keyed 5 Enhanced ES `s1b` 1 contract, $5 a day; keyed 2 Enhanced NQ `s1c` (delivered: `s1b`) 1 contract, $1 a day.

**Towards 50 million dollars.** The book at sizes between the two rules (geometric steps from the 90% size to the two-thirds size of every class-market):

| Sizes | Capital at 0.5% a day | Net a day | a year, % of that capital | Sharpe | Net a day since 2024 | Sharpe since 2024 | Largest drawdown, % of the capital |
|---|---:|---:|---:|---:|---:|---:|---:|
| 90% rule | $15,091,884 | $9,507 | 15.9% | 2.00 | $18,645 | 2.92 | 7.1% |
| a quarter of the way | $21,202,072 | $12,670 | 15.1% | 1.90 | $25,221 | 2.83 | 7.9% |
| half way | $33,118,989 | $18,695 | 14.2% | 1.79 | $38,061 | 2.74 | 8.1% |
| three quarters | $52,340,848 | $27,095 | 13.0% | 1.64 | $56,648 | 2.58 | 8.4% |
| two-thirds rule | $82,963,217 | $38,243 | 11.6% | 1.46 | $83,525 | 2.40 | 8.7% |

The book reaches 50 million at the sizes "three quarters" (and passes it between "half way" and "three quarters").

| Strategy | Market | Sharpe at one contract | Size (90%) | Net a day | Capital | Size (two thirds) | Net a day | Capital |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| AutoStrategy77 | ES | 1.26 | 27 | $1,922 | $5,386,389 | 150+ | $8,637 | $29,781,071 |
| AutoStrategy77 | NQ | 1.09 | 12 | $1,375 | $4,429,146 | 84 | $7,082 | $30,809,232 |
| Strategy66a | ES | 0.86 | 12 | $554 | $2,264,649 | 89 | $3,029 | $16,749,400 |
| Strategy66a | NQ | 0.92 | 7 | $584 | $2,234,785 | 44 | $2,709 | $14,037,695 |
| Strategy28 | NQ | 0.95 | 4 | $562 | $2,060,467 | 22 | $2,268 | $11,338,861 |
| keyed 115 | NQ | 1.47 | 2 | $549 | $1,265,336 | 10 | $1,984 | $6,365,609 |
| AutoStrategy93 | ES | 1.01 | 7 | $372 | $1,291,359 | 39 | $1,515 | $7,126,862 |
| Strategy1 | NQ | 0.93 | 3 | $455 | $1,715,824 | 12 | $1,367 | $6,885,818 |
| Strategy32 | NQ | 0.82 | 4 | $288 | $1,222,387 | 24 | $1,257 | $7,320,013 |
| AutoStrategy93 | NQ | 1.10 | 3 | $347 | $1,085,330 | 14 | $1,200 | $5,066,534 |
| AutoStrategy98 | NQ | 0.94 | 4 | $230 | $848,067 | 25 | $1,046 | $5,288,703 |
| Strategy60 | NQ | 1.14 | 2 | $391 | $1,199,413 | 6 | $880 | $3,604,821 |
| Strategy13 | NQ | 0.75 | 2 | $323 | $1,498,550 | 7 | $827 | $5,264,037 |
| Strategy57 | NQ | 0.98 | 3 | $151 | $531,185 | 15 | $550 | $2,639,026 |
| CHAuthorityVWAP_Simple_Fixed | NQ | 0.98 | 3 | $166 | $589,265 | 13 | $536 | $2,541,309 |
| AutoStrategy98 | ES | 0.67 | 5 | $107 | $551,850 | 30 | $470 | $3,312,623 |
| keyed 210A | NQ | 0.74 | 2 | $175 | $819,059 | 7 | $449 | $2,873,073 |
| Strategy3 | NQ | 0.74 | 1 | $203 | $873,820 | 3 | $423 | $2,629,374 |
| keyed 115 | ES | 0.71 | 2 | $147 | $717,986 | 7 | $387 | $2,519,719 |
| keyed 210B | NQ | 0.68 | 1 | $112 | $526,711 | 5 | $385 | $2,641,895 |
| Strategy60 | ES | 0.71 | 2 | $137 | $666,066 | 6 | $316 | $2,000,521 |
| keyed 134 | NQ | 0.59 | 2 | $76 | $442,660 | 7 | $194 | $1,550,161 |
| Strategy13 | ES | 0.37 | 1 | $49 | $414,044 | 5 | $167 | $2,075,866 |
| keyed 2 Enhanced | NQ | 1.21 | 2 | $46 | $129,542 | 9 | $150 | $584,386 |
| keyed 159 | NQ | 0.69 | 1 | $53 | $240,742 | 4 | $149 | $954,702 |
| Strategy3 | ES | 0.31 | 1 | $46 | $469,624 | 2 | $67 | $940,380 |
| CHAuthorityVWAP_Simple_Fixed | ES | 0.34 | 2 | $20 | $204,728 | 7 | $52 | $715,804 |
| Strategy57 | ES | 0.42 | 2 | $20 | $162,553 | 7 | $51 | $567,667 |
| keyed 134 | ES | 0.33 | 2 | $20 | $208,285 | 6 | $43 | $624,926 |
| Strategy32 | ES | 0.19 | 2 | $19 | $341,062 | 6 | $42 | $1,023,183 |
| keyed 5 Enhanced | ES | 0.10 | 1 | $5 | $158,847 | 1 | $5 | $158,847 |
| keyed 2 Enhanced | ES | 0.25 | 1 | $3 | $34,343 | 2 | $4 | $68,765 |

## MNQ and MES

| Size rule | Class-markets | Sum of the single capitals | Book: net a day | Sharpe | Before 2024: net a day (Sharpe) | Since 2024: net a day (Sharpe) | Book: capital at 0.5% a day | Largest drawdown | Mean (largest) correlation of days | Most contracts at one moment, long plus short |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 90% of the Sharpe ratio kept | 31 | $3,191,702 | $749 | 1.80 | $271 (1.00) | $1,525 (2.65) | $1,318,363 | $88,516 | 0.09 (0.75) | MNQ 47 (net 46), MES 39 (net 38) |
| two thirds kept | 31 | $18,152,430 | $3,295 | 1.25 | $593 (0.34) | $7,678 (2.13) | $8,356,259 | $738,766 | 0.09 (0.75) | MNQ 291 (net 276), MES 246 (net 241) |
| within the participation limit, each class-market at the smaller of its limit size and its most profitable size | 5 | $138,523 | $16 | 0.67 | −$0 (-0.02) | $42 (1.32) | $75,403 | $8,386 | 0.09 (0.50) | MNQ 3 (net 3), MES 4 (net 4) |
| two thirds kept, cut to the participation limit | 5 | $126,807 | $16 | 0.70 | −$0 (-0.01) | $42 (1.37) | $71,904 | $8,314 | 0.09 (0.50) | MNQ 3 (net 3), MES 3 (net 3) |
| within the participation limit, the best tested candidate of each class and market for that size | 9 | $453,562 | $76 | 0.94 | $17 (0.28) | $172 (1.62) | $256,097 | $27,548 | 0.07 (0.50) | MNQ 7 (net 7), MES 10 (net 10) |

The last row takes, for every class and market, the candidate of the final comparison that nets most a day at the smaller of the limit's size and its most profitable size (named on the class's page with its settings): keyed 115 MNQ `s2c` (delivered: `s1`) 2 contracts, $49 a day; keyed 115 MES `s1c` (delivered: `s1`) 7 contracts, $17 a day; keyed 159 MNQ `s2c` 2 contracts, $9 a day; keyed 134 MNQ `s1c` 1 contract, $4 a day; CHAuthorityVWAP_Simple_Fixed MES `s2` (delivered: `s2a`) 1 contract, $2 a day; CHAuthorityVWAP_Simple_Fixed MNQ `s1c` (delivered: `s2a`) 2 contracts, $1 a day; keyed 159 MES `s1b` (delivered: `s2c`) 5 contracts, $1 a day; keyed 134 MES `s1c` 2 contracts, $0 a day; keyed 2 Enhanced MES `s1b` 1 contract, $0 a day.

The micro contracts start later than the minis: the table counts a day before a market's first data, and a day its data lack, as no result. On the days both micro markets have data (from 2021-12-01):

| Size rule | Days | Net a day | Sharpe | Capital at 0.5% a day |
|---|---:|---:|---:|---:|
| 90% of the Sharpe ratio kept | 1,274 | $1,027 | 2.09 | $1,561,040 |
| two thirds kept | 1,274 | $4,759 | 1.53 | $9,889,561 |

| Strategy | Market | Sharpe at one contract | Size (90%) | Net a day | Capital | Size (two thirds) | Net a day | Capital |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| AutoStrategy77 | MNQ | 1.02 | 15 | $164 | $563,418 | 118 | $948 | $4,415,462 |
| AutoStrategy77 | MES | 1.39 | 16 | $143 | $360,107 | 124 | $814 | $2,777,352 |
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
| keyed 210A | MNQ | 0.69 | 2 | $16 | $82,214 | 6 | $38 | $246,974 |
| keyed 210B | MNQ | 0.61 | 1 | $10 | $53,348 | 5 | $35 | $267,534 |
| Strategy60 | MES | 0.72 | 1 | $9 | $37,825 | 5 | $29 | $189,451 |
| Strategy57 | MNQ | 0.64 | 2 | $6 | $31,500 | 10 | $22 | $157,292 |
| Strategy32 | MES | 0.43 | 2 | $5 | $38,706 | 10 | $18 | $193,511 |
| keyed 159 | MNQ | 0.68 | 1 | $5 | $24,252 | 5 | $18 | $120,717 |
| keyed 134 | MNQ | 0.52 | 2 | $7 | $44,935 | 7 | $18 | $157,326 |
| CHAuthorityVWAP_Simple_Fixed | MES | 0.59 | 2 | $4 | $23,835 | 10 | $15 | $118,715 |
| keyed 2 Enhanced | MNQ | 0.95 | 2 | $4 | $13,236 | 7 | $9 | $46,516 |
| keyed 115 | MES | 0.32 | 1 | $4 | $40,755 | 2 | $6 | $81,611 |
| Strategy13 | MES | 0.13 | 1 | $2 | $45,401 | 1 | $2 | $45,401 |
| Strategy57 | MES | 0.26 | 1 | $1 | $8,194 | 3 | $1 | $24,566 |
| keyed 5 Enhanced | MES | 0.07 | 1 | $0 | $17,918 | 1 | $0 | $17,918 |
| keyed 134 | MES | 0.09 | 1 | $0 | $11,711 | 1 | $0 | $11,711 |
| keyed 2 Enhanced | MES | 0.11 | 1 | $0 | $3,474 | 1 | $0 | $3,474 |

The single pages of the author's classes (linked from the [README](README.md) and the [catalogue](../CATALOGUE.md)) give, for every class and market, these sizes with the result at each and the share of orders above the participation limit at one contract.
