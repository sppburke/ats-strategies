# The optimized ATS strategies as one book

Written 2026-11-29 22:03 Central by the study's generator (`book_page.py`). Every delivered Optimized version (the author's open-source classes and the open-source replicas of the
keyed strategies) decided so far, held side by side at sizes the study's cost model computes. It answers one question: how much capital could the set carry, in the model.

How to read it:

- *Size* is the number of contracts up to which the cost model (fees, half-spread, market impact; not measurements of real fills) keeps 90% or two thirds of the one-contract Sharpe ratio.
- *Capital* is the account size at which the daily standard deviation of the position or of the whole book is 0.5% of it. It is a historical volatility equivalent, not a margin or a tested account size. The
  book's capital is smaller than the sum of the single ones because the strategies' days are nearly uncorrelated; its Sharpe ratio is higher for the same reason.
- A market on which the delivered settings do not pay at one contract is left out: that screen, like the settings themselves, uses the whole history (hindsight). Net results are after the modeled costs at
  that size, per session day, idle days included.
- **What it does not show.** The settings were chosen on the same history (2019-01-02 to 2026-11-13; MNQ from 2019-05-06, MES from 2021-12-01), so the figures are not out-of-sample. Most of the
  result falls in 2024 to 2026 (the tables give both periods). Most sizes exceed the model's own participation limit (at most 10% of the entries and of the market and stop exits larger than a share of the
  minute's forecast volume): the row *within the participation limit* is what is left when every class-market is cut to it. Orders of several classes in the same minute, or a reversal's two orders, are
  priced separately; working larger orders over several minutes would mean other fills and another result. Margin is not modeled. The mini book and the micro book are alternatives: they trade the same
  two indices on the same signals. Nothing here is advice.

## NQ and ES

| Size rule | Class-markets | Sum of the single capitals | Book: net a day | Sharpe | Before 2024: net a day (Sharpe) | Since 2024: net a day (Sharpe) | Book: capital at 0.5% a day | Largest drawdown | Mean (largest) correlation of days | Most contracts at one moment, long plus short |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 90% of the Sharpe ratio kept | 30 | $31,915,345 | $8,854 | 1.95 | $4,114 (1.20) | $17,098 (2.85) | $14,436,840 | $993,113 | 0.09 (0.76) | NQ 45 (net 45), ES 60 (net 57) |
| two thirds kept | 30 | $168,331,110 | $36,260 | 1.43 | $12,846 (0.66) | $76,973 (2.33) | $80,394,775 | $6,509,397 | 0.09 (0.76) | NQ 249 (net 249), ES 344 (net 337) |
| within the participation limit | 7 | $4,405,470 | $600 | 0.80 | $60 (0.10) | $1,540 (1.62) | $2,385,084 | $265,667 | 0.04 (0.49) | NQ 7 (net 7), ES 19 (net 19) |
| within the participation limit, the best tested candidate of each class and market for that size | 12 | $12,258,782 | $1,995 | 0.78 | $971 (0.44) | $3,777 (1.22) | $8,173,279 | $936,103 | 0.06 (0.68) | NQ 14 (net 14), ES 33 (net 32) |

The last row takes, for every class and market, the candidate of the final comparison that nets most a day at the size the limit allows (named on the class's page with its settings): keyed 115 NQ `s2c` (delivered: `s1`) 4 contracts, $923 a day; keyed 115 ES `s2c` (delivered: `s1`) 16 contracts, $593 a day; keyed 159 NQ `s2c` 4 contracts, $149 a day; keyed 134 NQ `s1c` 3 contracts, $106 a day; AutoStrategy93 ES `s2` 1 contract, $72 a day; keyed 134 ES `s1c` 12 contracts, $56 a day; Strategy32 ES `s1b` (delivered: `reference`) 2 contracts, $41 a day; keyed 159 ES `s1` (delivered: `s2c`) 3 contracts, $23 a day; CHAuthorityVWAP_Simple_Fixed ES `s2a` (delivered: `s1`) 1 contract, $11 a day; CHAuthorityVWAP_Simple_Fixed NQ `s1c` (delivered: `s2a`) 3 contracts, $11 a day; keyed 2 Enhanced ES `s1b` 3 contracts, $5 a day; keyed 5 Enhanced ES `s1b` 1 contract, $5 a day.

**Towards 50 million dollars.** The book at sizes between the two rules (geometric steps from the 90% size to the two-thirds size of every class-market):

| Sizes | Capital at 0.5% a day | Net a day | a year, % of that capital | Sharpe | Net a day since 2024 | Sharpe since 2024 | Largest drawdown, % of the capital |
|---|---:|---:|---:|---:|---:|---:|---:|
| 90% rule | $14,436,840 | $8,854 | 15.5% | 1.95 | $17,098 | 2.85 | 6.9% |
| a quarter of the way | $20,462,298 | $11,900 | 14.7% | 1.85 | $23,181 | 2.75 | 7.4% |
| half way | $32,022,605 | $17,602 | 13.9% | 1.75 | $35,049 | 2.66 | 7.5% |
| three quarters | $50,633,464 | $25,617 | 12.7% | 1.61 | $52,227 | 2.50 | 7.8% |
| two-thirds rule | $80,394,775 | $36,260 | 11.4% | 1.43 | $76,973 | 2.33 | 8.1% |

The book reaches 50 million at the sizes "three quarters" (and passes it between "half way" and "three quarters").

| Strategy | Market | Sharpe at one contract | Size (90%) | Net a day | Capital | Size (two thirds) | Net a day | Capital |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| AutoStrategy77 | ES | 1.26 | 27 | $1,922 | $5,386,389 | 150 | $8,637 | $29,781,071 |
| AutoStrategy77 | NQ | 1.09 | 12 | $1,375 | $4,429,146 | 84 | $7,082 | $30,809,232 |
| Strategy66a | ES | 0.86 | 12 | $554 | $2,264,649 | 89 | $3,029 | $16,749,400 |
| Strategy66a | NQ | 0.92 | 7 | $584 | $2,234,785 | 44 | $2,709 | $14,037,695 |
| AutoStrategy93 | ES | 1.16 | 9 | $578 | $1,756,199 | 54 | $2,524 | $10,334,893 |
| keyed 115 | NQ | 1.47 | 2 | $549 | $1,265,336 | 10 | $1,984 | $6,365,609 |
| Strategy1 | NQ | 0.93 | 3 | $455 | $1,715,824 | 12 | $1,367 | $6,885,818 |
| AutoStrategy93 | NQ | 1.10 | 3 | $347 | $1,085,330 | 14 | $1,200 | $5,066,534 |
| Strategy32 | NQ | 0.84 | 4 | $249 | $1,031,855 | 24 | $1,090 | $6,191,107 |
| AutoStrategy98 | NQ | 0.94 | 4 | $230 | $848,067 | 25 | $1,046 | $5,288,703 |
| Strategy13 | NQ | 0.78 | 2 | $327 | $1,444,706 | 7 | $854 | $5,075,309 |
| Strategy3 | NQ | 1.06 | 1 | $285 | $852,081 | 3 | $596 | $2,565,305 |
| Strategy57 | NQ | 0.98 | 3 | $151 | $531,185 | 15 | $550 | $2,639,026 |
| CHAuthorityVWAP_Simple_Fixed | NQ | 0.98 | 3 | $166 | $589,265 | 13 | $536 | $2,541,309 |
| AutoStrategy98 | ES | 0.67 | 5 | $107 | $551,850 | 30 | $470 | $3,312,623 |
| keyed 210A | NQ | 0.74 | 2 | $175 | $819,059 | 7 | $449 | $2,873,073 |
| keyed 115 | ES | 0.71 | 2 | $147 | $717,986 | 7 | $387 | $2,519,719 |
| keyed 210B | NQ | 0.68 | 1 | $112 | $526,711 | 5 | $385 | $2,641,895 |
| Strategy28 | NQ | 0.57 | 2 | $171 | $1,053,852 | 6 | $381 | $3,162,689 |
| keyed 134 | NQ | 0.59 | 2 | $76 | $442,660 | 7 | $194 | $1,550,161 |
| Strategy13 | ES | 0.37 | 1 | $49 | $414,044 | 5 | $167 | $2,075,866 |
| keyed 2 Enhanced | NQ | 1.21 | 2 | $46 | $129,542 | 9 | $150 | $584,386 |
| keyed 159 | NQ | 0.69 | 1 | $53 | $240,742 | 4 | $149 | $954,702 |
| CHAuthorityVWAP_Simple_Fixed | ES | 0.56 | 2 | $34 | $209,369 | 9 | $111 | $941,220 |
| Strategy3 | ES | 0.31 | 1 | $46 | $469,624 | 2 | $67 | $940,380 |
| Strategy57 | ES | 0.42 | 2 | $20 | $162,553 | 7 | $51 | $567,667 |
| keyed 134 | ES | 0.33 | 2 | $20 | $208,285 | 6 | $43 | $624,926 |
| Strategy32 | ES | 0.19 | 2 | $19 | $341,062 | 6 | $42 | $1,023,183 |
| keyed 5 Enhanced | ES | 0.10 | 1 | $5 | $158,847 | 1 | $5 | $158,847 |
| keyed 2 Enhanced | ES | 0.25 | 1 | $3 | $34,343 | 2 | $4 | $68,765 |

## MNQ and MES

| Size rule | Class-markets | Sum of the single capitals | Book: net a day | Sharpe | Before 2024: net a day (Sharpe) | Since 2024: net a day (Sharpe) | Book: capital at 0.5% a day | Largest drawdown | Mean (largest) correlation of days | Most contracts at one moment, long plus short |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 90% of the Sharpe ratio kept | 30 | $3,000,856 | $697 | 1.76 | $249 (0.95) | $1,424 (2.62) | $1,257,184 | $75,303 | 0.08 (0.75) | MNQ 48 (net 48), MES 39 (net 37) |
| two thirds kept | 30 | $17,024,558 | $3,114 | 1.22 | $567 (0.33) | $7,244 (2.08) | $8,095,474 | $655,259 | 0.08 (0.75) | MNQ 286 (net 286), MES 246 (net 242) |
| within the participation limit | 5 | $197,140 | $14 | 0.43 | −$2 (-0.08) | $41 (0.93) | $104,697 | $13,240 | 0.09 (0.50) | MNQ 3 (net 3), MES 9 (net 9) |
| within the participation limit, the best tested candidate of each class and market for that size | 8 | $430,136 | $76 | 0.95 | $17 (0.29) | $171 (1.63) | $253,592 | $27,032 | 0.06 (0.41) | MNQ 7 (net 7), MES 12 (net 12) |

The last row takes, for every class and market, the candidate of the final comparison that nets most a day at the size the limit allows (named on the class's page with its settings): keyed 115 MNQ `s2c` (delivered: `s1`) 2 contracts, $49 a day; keyed 115 MES `s1c` (delivered: `s1`) 7 contracts, $17 a day; keyed 159 MNQ `s2c` 2 contracts, $9 a day; keyed 134 MNQ `s1c` 1 contract, $4 a day; CHAuthorityVWAP_Simple_Fixed MES `s2` (delivered: `s1`) 1 contract, $2 a day; CHAuthorityVWAP_Simple_Fixed MNQ `s1c` (delivered: `s2a`) 2 contracts, $1 a day; keyed 159 MES `s1b` (delivered: `s2c`) 5 contracts, $1 a day; keyed 2 Enhanced MES `s1b` 1 contract, $0 a day.

The micro contracts start later than the minis: the table counts a day before a market's first data, and a day its data lack, as no result. On the days both micro markets have data (from 2021-12-01):

| Size rule | Days | Net a day | Sharpe | Capital at 0.5% a day |
|---|---:|---:|---:|---:|
| 90% of the Sharpe ratio kept | 1,274 | $943 | 2.01 | $1,491,975 |
| two thirds kept | 1,274 | $4,416 | 1.46 | $9,594,532 |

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
| AutoStrategy93 | MES | 1.10 | 6 | $40 | $126,938 | 33 | $158 | $684,824 |
| Strategy13 | MNQ | 0.72 | 2 | $31 | $147,311 | 8 | $91 | $591,335 |
| AutoStrategy98 | MES | 0.87 | 5 | $15 | $59,515 | 29 | $63 | $345,763 |
| Strategy3 | MNQ | 0.94 | 1 | $26 | $86,876 | 3 | $56 | $261,328 |
| Strategy32 | MNQ | 0.53 | 3 | $13 | $87,063 | 15 | $49 | $435,786 |
| CHAuthorityVWAP_Simple_Fixed | MNQ | 0.79 | 3 | $13 | $59,525 | 13 | $43 | $257,015 |
| Strategy28 | MES | 0.61 | 3 | $15 | $83,252 | 12 | $43 | $332,928 |
| keyed 210A | MNQ | 0.69 | 2 | $16 | $82,214 | 6 | $38 | $246,974 |
| keyed 210B | MNQ | 0.61 | 1 | $10 | $53,348 | 5 | $35 | $267,534 |
| Strategy57 | MNQ | 0.64 | 2 | $6 | $31,500 | 10 | $22 | $157,292 |
| Strategy32 | MES | 0.43 | 2 | $5 | $38,706 | 10 | $18 | $193,511 |
| keyed 159 | MNQ | 0.68 | 1 | $5 | $24,252 | 5 | $18 | $120,717 |
| keyed 134 | MNQ | 0.52 | 2 | $7 | $44,935 | 7 | $18 | $157,326 |
| CHAuthorityVWAP_Simple_Fixed | MES | 0.57 | 2 | $4 | $23,273 | 7 | $10 | $81,253 |
| keyed 2 Enhanced | MNQ | 0.95 | 2 | $4 | $13,236 | 7 | $9 | $46,516 |
| keyed 115 | MES | 0.32 | 1 | $4 | $40,755 | 2 | $6 | $81,611 |
| Strategy13 | MES | 0.13 | 1 | $2 | $45,401 | 1 | $2 | $45,401 |
| Strategy57 | MES | 0.26 | 1 | $1 | $8,194 | 3 | $1 | $24,566 |
| keyed 5 Enhanced | MES | 0.07 | 1 | $0 | $17,918 | 1 | $0 | $17,918 |
| keyed 134 | MES | 0.09 | 1 | $0 | $11,711 | 1 | $0 | $11,711 |
| Strategy28 | MNQ | 0.02 | 1 | $0 | $53,098 | 1 | $0 | $53,098 |
| keyed 2 Enhanced | MES | 0.11 | 1 | $0 | $3,474 | 1 | $0 | $3,474 |

The single pages of the author's classes (linked from the [README](README.md) and the [catalogue](../CATALOGUE.md)) give, for every class and market, these sizes with the result at each and the share of orders above the participation limit at one contract.
