# The optimized ATS strategies as one book

Written 2026-11-29 20:41 Central by the study's generator (`book_page.py`). Every delivered Optimized version (the author's open-source classes and the open-source replicas of the
keyed strategies) decided so far, held side by side, with the sizes the study's cost model allows. It answers one question: how much capital could the set carry.

How to read it:

- *Size* is the number of contracts up to which the cost model (fees, half-spread, market impact; not measurements of real fills) keeps 90% or two thirds of the one-contract Sharpe ratio.
- *Capital* is the account size at which the daily standard deviation of the position or of the whole book is 0.5% of it. The book's capital is smaller than the sum of the single ones
  because the strategies' days are nearly uncorrelated; its Sharpe ratio is higher for the same reason.
- A market on which the delivered settings do not pay at one contract is left out. Net results are after the modeled costs at that size, per session day, idle days included.
- **What it does not show.** The settings were chosen on the same history (2019-01-02 to 2026-11-13; MNQ and MES from 2019-05-06 and 2021-12-01), so the figures are not out-of-sample. The impact of
  one strategy's orders on another's fills in the same minute is not modeled. Many entries fall in thin minutes: the model's participation limit (a share of the minute's forecast volume) is exceeded by
  part of the orders already at one contract for most classes (each page gives the share), so the larger sizes need orders worked over several minutes. Nothing here is advice.

## NQ and ES

| Size rule | Class-markets | Sum of the single capitals | Book: net a day | Book: Sharpe | Book: net a day since 2024 | Sharpe since 2024 | Book: capital at 0.5% a day | Largest drawdown | Mean correlation of days |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 90% of the Sharpe ratio kept | 24 | $18,186,831 | $4,645 | 2.14 | $9,566 | 3.29 | $6,881,715 | $443,554 | 0.06 |
| two thirds kept | 24 | $94,743,427 | $17,852 | 1.50 | $42,472 | 2.67 | $37,663,302 | $2,713,166 | 0.06 |

**Towards 50 million dollars.** The book at sizes between the two rules (geometric steps from the 90% size to the two-thirds size of every class-market):

| Sizes | Capital at 0.5% a day | Net a day | a year, % of that capital | Sharpe | Net a day since 2024 | Sharpe since 2024 | Largest drawdown, % of the capital |
|---|---:|---:|---:|---:|---:|---:|---:|
| 90% rule | $6,881,715 | $4,645 | 17.0% | 2.14 | $9,566 | 3.29 | 6.4% |
| a quarter of the way | $9,045,839 | $5,832 | 16.2% | 2.05 | $12,290 | 3.22 | 6.4% |
| half way | $14,782,409 | $8,848 | 15.1% | 1.90 | $19,118 | 3.06 | 6.8% |
| three quarters | $23,350,142 | $12,725 | 13.7% | 1.73 | $28,560 | 2.89 | 6.9% |
| two-thirds rule | $37,663,302 | $17,852 | 11.9% | 1.50 | $42,472 | 2.67 | 7.2% |

With the classes decided so far the book carries $37,663,302 at the two-thirds rule; 50 million is not reached yet (more classes are being decided).

| Strategy | Market | Sharpe at one contract | Size (90%) | Net a day | Capital | Size (two thirds) | Net a day | Capital |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy66a | ES | 0.86 | 12 | $554 | $2,264,649 | 89 | $3,029 | $16,749,400 |
| Strategy66a | NQ | 0.92 | 7 | $584 | $2,234,785 | 44 | $2,709 | $14,037,695 |
| keyed 115 | NQ | 1.47 | 2 | $549 | $1,265,336 | 10 | $1,984 | $6,365,609 |
| AutoStrategy93 | ES | 1.01 | 7 | $372 | $1,291,359 | 39 | $1,515 | $7,126,862 |
| Strategy32 | NQ | 0.76 | 6 | $261 | $1,198,448 | 41 | $1,307 | $8,191,353 |
| AutoStrategy93 | NQ | 1.10 | 3 | $347 | $1,085,330 | 14 | $1,200 | $5,066,534 |
| AutoStrategy98 | NQ | 0.96 | 5 | $287 | $1,059,647 | 26 | $1,106 | $5,498,351 |
| Strategy1 | NQ | 0.73 | 2 | $260 | $1,218,407 | 8 | $763 | $4,886,276 |
| Strategy3 | NQ | 1.06 | 1 | $285 | $852,081 | 3 | $596 | $2,565,305 |
| Strategy57 | NQ | 0.98 | 3 | $151 | $531,185 | 15 | $550 | $2,639,026 |
| CHAuthorityVWAP_Simple_Fixed | NQ | 0.98 | 3 | $166 | $589,265 | 13 | $536 | $2,541,309 |
| AutoStrategy98 | ES | 0.69 | 5 | $110 | $551,513 | 31 | $501 | $3,420,538 |
| keyed 210A | NQ | 0.74 | 2 | $175 | $819,059 | 7 | $449 | $2,873,073 |
| keyed 115 | ES | 0.71 | 2 | $147 | $717,986 | 7 | $387 | $2,519,719 |
| keyed 210B | NQ | 0.68 | 1 | $112 | $526,711 | 5 | $385 | $2,641,895 |
| keyed 134 | NQ | 0.59 | 2 | $76 | $442,660 | 7 | $194 | $1,550,161 |
| Strategy32 | ES | 0.37 | 4 | $42 | $399,370 | 24 | $186 | $2,395,225 |
| keyed 2 Enhanced | NQ | 1.21 | 2 | $46 | $129,542 | 9 | $150 | $584,386 |
| keyed 159 | NQ | 0.69 | 1 | $53 | $240,742 | 4 | $149 | $954,702 |
| CHAuthorityVWAP_Simple_Fixed | ES | 0.34 | 2 | $20 | $204,728 | 7 | $52 | $715,804 |
| Strategy57 | ES | 0.42 | 2 | $20 | $162,553 | 7 | $51 | $567,667 |
| keyed 134 | ES | 0.33 | 2 | $20 | $208,285 | 6 | $43 | $624,926 |
| keyed 5 Enhanced | ES | 0.10 | 1 | $5 | $158,847 | 1 | $5 | $158,847 |
| keyed 2 Enhanced | ES | 0.25 | 1 | $3 | $34,343 | 2 | $4 | $68,765 |

## MNQ and MES

| Size rule | Class-markets | Sum of the single capitals | Book: net a day | Book: Sharpe | Book: net a day since 2024 | Sharpe since 2024 | Book: capital at 0.5% a day | Largest drawdown | Mean correlation of days |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 90% of the Sharpe ratio kept | 23 | $1,578,638 | $356 | 1.96 | $736 | 2.99 | $575,987 | $39,600 | 0.06 |
| two thirds kept | 23 | $7,949,263 | $1,357 | 1.49 | $3,312 | 2.69 | $2,897,463 | $261,749 | 0.06 |

| Strategy | Market | Sharpe at one contract | Size (90%) | Net a day | Capital | Size (two thirds) | Net a day | Capital |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| AutoStrategy93 | MNQ | 1.17 | 4 | $49 | $146,287 | 25 | $229 | $922,158 |
| keyed 115 | MNQ | 1.39 | 2 | $53 | $129,326 | 10 | $194 | $649,987 |
| Strategy66a | MNQ | 0.76 | 6 | $43 | $199,477 | 36 | $191 | $1,198,952 |
| AutoStrategy98 | MNQ | 1.05 | 6 | $38 | $125,714 | 38 | $176 | $794,908 |
| Strategy66a | MES | 0.78 | 7 | $34 | $152,914 | 45 | $161 | $981,032 |
| AutoStrategy93 | MES | 1.05 | 5 | $29 | $97,421 | 28 | $121 | $544,113 |
| Strategy1 | MNQ | 0.67 | 2 | $24 | $125,381 | 8 | $72 | $502,941 |
| AutoStrategy98 | MES | 0.89 | 5 | $15 | $59,496 | 30 | $67 | $357,562 |
| Strategy3 | MNQ | 0.94 | 1 | $26 | $86,876 | 3 | $56 | $261,328 |
| CHAuthorityVWAP_Simple_Fixed | MNQ | 0.79 | 3 | $13 | $59,525 | 13 | $43 | $257,015 |
| keyed 210A | MNQ | 0.69 | 2 | $16 | $82,214 | 6 | $38 | $246,974 |
| keyed 210B | MNQ | 0.61 | 1 | $10 | $53,348 | 5 | $35 | $267,534 |
| Strategy57 | MNQ | 0.64 | 2 | $6 | $31,500 | 10 | $22 | $157,292 |
| keyed 159 | MNQ | 0.68 | 1 | $5 | $24,252 | 5 | $18 | $120,717 |
| keyed 134 | MNQ | 0.52 | 2 | $7 | $44,935 | 7 | $18 | $157,326 |
| CHAuthorityVWAP_Simple_Fixed | MES | 0.59 | 2 | $4 | $23,835 | 10 | $15 | $118,715 |
| Strategy32 | MNQ | 0.28 | 2 | $3 | $40,849 | 11 | $14 | $224,911 |
| keyed 2 Enhanced | MNQ | 0.95 | 2 | $4 | $13,236 | 7 | $9 | $46,516 |
| keyed 115 | MES | 0.32 | 1 | $4 | $40,755 | 2 | $6 | $81,611 |
| Strategy57 | MES | 0.26 | 1 | $1 | $8,194 | 3 | $1 | $24,566 |
| keyed 5 Enhanced | MES | 0.07 | 1 | $0 | $17,918 | 1 | $0 | $17,918 |
| keyed 134 | MES | 0.09 | 1 | $0 | $11,711 | 1 | $0 | $11,711 |
| keyed 2 Enhanced | MES | 0.11 | 1 | $0 | $3,474 | 1 | $0 | $3,474 |

The single pages (linked from the [README](README.md) and the [catalogue](../CATALOGUE.md)) give, for every class and market, the same sizes with the result at each and the share of orders above the participation limit.
