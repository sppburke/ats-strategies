# The optimized ATS strategies as one book

Written 2026-11-30 18:09 Central by the study's generator (`book_page.py`). Every delivered Optimized version (the author's open-source classes and the open-source replicas of the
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
| 90% of the Sharpe ratio kept | 95 | $89,762,810 | $20,320 | 2.21 | $8,586 (1.37) | $40,725 (3.21) | $29,203,178 | $1,576,984 | 0.07 (0.91) | NQ 86 (net 84), ES 116 (net 104) |
| two thirds kept | 95 | $479,674,665 | $83,094 | 1.70 | $23,893 (0.70) | $186,039 (2.79) | $155,241,663 | $10,323,550 | 0.07 (0.91) | NQ 463 (net 460), ES 708 (net 653) |
| within the participation limit, each class-market at the smaller of its limit size and its most profitable size | 17 | $6,755,858 | $1,056 | 1.11 | $249 (0.34) | $2,459 (1.99) | $3,019,826 | $258,898 | 0.06 (0.53) | NQ 7 (net 7), ES 26 (net 24) |
| two thirds kept, cut to the participation limit | 17 | $6,096,235 | $1,042 | 1.22 | $246 (0.38) | $2,426 (2.16) | $2,706,517 | $219,530 | 0.06 (0.53) | NQ 7 (net 7), ES 19 (net 18) |
| within the participation limit, the best tested candidate of each class and market for that size | 28 | $16,798,147 | $2,728 | 0.91 | $1,145 (0.45) | $5,481 (1.51) | $9,471,660 | $944,534 | 0.06 (0.68) | NQ 15 (net 15), ES 50 (net 50) |

The last row takes, for every class and market, the candidate of the final comparison that nets most a day at the smaller of the limit's size and its most profitable size (named on the class's page with its settings): keyed 115 NQ `s2c` (delivered: `s1`) 4 contracts, $923 a day; keyed 115 ES `s2c` (delivered: `s1`) 16 contracts, $593 a day; keyed 159 NQ `s2c` 4 contracts, $149 a day; Strategy15c_Enhanced ES `s2` 3 contracts, $120 a day; Strategy42_A_Enhanced ES `s1h` (delivered: `s2`) 9 contracts, $119 a day; keyed 134 NQ `s1c` 3 contracts, $106 a day; AIStrategy9LongandShort ES `s1` (delivered: `s2`) 1 contract, $99 a day; Strategy3_D_Enhanced ES `s1c` (delivered: `s1h`) 2 contracts, $90 a day; AutoStrategy93 ES `s2` (delivered: `s1`) 1 contract, $72 a day; keyed 134 ES `s1c` 12 contracts, $56 a day; Strategy40 ES `s2` 1 contract, $50 a day; Strategy95 ES `s1b` (delivered: `reference`) 1 contract, $48 a day; Strategy42_A_Enhanced NQ `s1h` (delivered: `s2`) 2 contracts, $44 a day; Strategy32 ES `s1b` (delivered: `reference`) 2 contracts, $41 a day; and 14 smaller ones.

**Towards 50 million dollars.** The book at sizes between the two rules (geometric steps from the 90% size to the two-thirds size of every class-market):

| Sizes | Capital at 0.5% a day | Net a day | a year, % of that capital | Sharpe | Net a day since 2024 | Sharpe since 2024 | Largest drawdown, % of the capital |
|---|---:|---:|---:|---:|---:|---:|---:|
| 90% rule | $29,203,178 | $20,320 | 17.5% | 2.21 | $40,725 | 3.21 | 5.4% |
| a quarter of the way | $38,965,844 | $26,936 | 17.4% | 2.19 | $54,926 | 3.27 | 6.1% |
| half way | $62,781,782 | $40,648 | 16.3% | 2.06 | $84,622 | 3.12 | 6.2% |
| three quarters | $97,542,814 | $58,547 | 15.1% | 1.91 | $125,285 | 2.98 | 6.4% |
| two-thirds rule | $155,241,663 | $83,094 | 13.5% | 1.70 | $186,039 | 2.79 | 6.6% |

The book reaches 50 million at the sizes "half way" (and passes it between "a quarter of the way" and "half way").

**Only where the evidence is strongest** (the class-markets of the author's classes whose walk-forward score in the first search and whose mean score over five neighbouring bar lengths are both at least 0.5, listed in the [README](README.md); chosen with those tests in view, so these figures are still in sample): AutoStrategy77 ES, AutoStrategy77 NQ, CHAuthorityVWAP_Simple_Fixed ES, Strategy1 NQ, Strategy13 NQ, Strategy3 NQ, Strategy40 NQ, Strategy57 ES, Strategy57 NQ.

| Sizes | Class-markets | Capital at 0.5% a day | Net a day | a year, % of that capital | Sharpe | Net a day since 2024 | Sharpe since 2024 | Largest drawdown, % of the capital |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 90% rule | 9 | $10,989,111 | $5,129 | 11.8% | 1.48 | $9,910 | 2.12 | 9.7% |
| a quarter of the way | 9 | $16,377,349 | $7,202 | 11.1% | 1.40 | $14,035 | 2.02 | 10.5% |
| half way | 9 | $25,612,373 | $10,517 | 10.3% | 1.30 | $20,795 | 1.91 | 11.0% |
| three quarters | 9 | $40,798,780 | $15,549 | 9.6% | 1.21 | $31,204 | 1.80 | 11.2% |
| two-thirds rule | 9 | $64,674,972 | $22,052 | 8.6% | 1.08 | $45,071 | 1.64 | 11.7% |

| Strategy | Market | Sharpe at one contract | Size (90%) | Net a day | Capital | Size (two thirds) | Net a day | Capital |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| AutoStrategy77 | ES | 1.26 | 27 | $1,922 | $5,386,389 | 150+ | $8,637 | $29,781,071 |
| AutoStrategy77 | NQ | 1.09 | 12 | $1,375 | $4,429,146 | 84 | $7,082 | $30,809,232 |
| Strategy15c_Enhanced | ES | 0.81 | 16 | $592 | $2,579,587 | 123 | $3,354 | $19,743,141 |
| AIStrategy9LongandShort | NQ | 0.92 | 4 | $705 | $2,644,540 | 26 | $3,327 | $17,174,266 |
| AIStrategy9LongandShort | ES | 0.86 | 7 | $633 | $2,570,583 | 49 | $3,262 | $17,983,214 |
| Strategy40 | NQ | 0.95 | 8 | $659 | $2,425,601 | 52 | $3,064 | $15,315,873 |
| Strategy66a | ES | 0.86 | 12 | $554 | $2,264,649 | 89 | $3,029 | $16,749,400 |
| Strategy45 | ES | 1.09 | 15 | $491 | $1,577,918 | 115 | $2,764 | $12,023,181 |
| Strategy66a | NQ | 0.92 | 7 | $584 | $2,234,785 | 44 | $2,709 | $14,037,695 |
| Strategy41a | NQ | 0.66 | 8 | $512 | $2,697,656 | 57 | $2,695 | $19,280,543 |
| AutoStrategy | ES | 0.74 | 8 | $475 | $2,255,140 | 51 | $2,241 | $14,378,487 |
| keyed 115 | NQ | 1.47 | 2 | $549 | $1,265,336 | 10 | $1,984 | $6,365,609 |
| Strategy40 | ES | 0.77 | 9 | $403 | $1,833,693 | 61 | $1,951 | $12,062,966 |
| Strategy2 | NQ | 0.93 | 4 | $400 | $1,506,554 | 21 | $1,557 | $7,915,176 |
| AutoStrategy93 | ES | 1.01 | 7 | $372 | $1,291,359 | 39 | $1,515 | $7,126,862 |
| AutoStrategy | NQ | 0.69 | 4 | $388 | $1,961,918 | 20 | $1,430 | $9,806,227 |
| Strategy26 | NQ | 0.78 | 4 | $372 | $1,666,216 | 20 | $1,388 | $8,334,258 |
| Strategy24 | ES | 0.76 | 6 | $316 | $1,467,392 | 35 | $1,370 | $8,561,211 |
| Strategy1 | NQ | 0.93 | 3 | $455 | $1,715,824 | 12 | $1,367 | $6,885,818 |
| Strategy24 | NQ | 0.70 | 3 | $313 | $1,527,650 | 18 | $1,363 | $9,168,528 |
| Strategy32 | NQ | 0.82 | 4 | $288 | $1,222,387 | 24 | $1,257 | $7,320,013 |
| Strategy30 | NQ | 0.70 | 4 | $300 | $1,497,383 | 22 | $1,218 | $8,225,074 |
| AutoStrategy93 | NQ | 1.10 | 3 | $347 | $1,085,330 | 14 | $1,200 | $5,066,534 |
| Strategy26 | ES | 0.67 | 6 | $270 | $1,418,570 | 35 | $1,169 | $8,285,466 |
| Strategy50c1 | NQ | 0.69 | 6 | $247 | $1,262,505 | 38 | $1,145 | $7,939,714 |
| Strategy11 | NQ | 0.83 | 2 | $342 | $1,405,935 | 9 | $1,105 | $6,347,635 |
| Strategy42_A_Enhanced | ES | 0.81 | 10 | $204 | $885,382 | 72 | $1,083 | $6,389,032 |
| AutoStrategy98 | NQ | 0.94 | 4 | $230 | $848,067 | 25 | $1,046 | $5,288,703 |
| Strategy3_D_Enhanced | NQ | 0.95 | 2 | $408 | $1,501,773 | 6 | $907 | $4,522,360 |
| Strategy50c1 | ES | 0.56 | 9 | $175 | $1,100,958 | 62 | $887 | $7,556,658 |
| Strategy60 | NQ | 1.14 | 2 | $391 | $1,199,413 | 6 | $880 | $3,604,821 |
| Strategy13 | NQ | 0.75 | 2 | $323 | $1,498,550 | 7 | $827 | $5,264,037 |
| Strategy41a | ES | 0.37 | 7 | $161 | $1,530,237 | 45 | $764 | $9,849,755 |
| Strategy29 | NQ | 0.66 | 2 | $243 | $1,258,873 | 8 | $714 | $5,041,819 |
| Strategy49 | NQ | 0.83 | 3 | $199 | $832,716 | 14 | $682 | $3,884,372 |
| Strategy95 | NQ | 0.37 | 4 | $173 | $1,639,799 | 20 | $644 | $8,200,190 |
| Strategy31 | NQ | 1.03 | 1 | $195 | $603,844 | 4 | $557 | $2,420,606 |
| Strategy28 | NQ | 0.59 | 2 | $191 | $1,107,008 | 8 | $556 | $4,431,008 |
| Strategy57 | NQ | 0.98 | 3 | $151 | $531,185 | 15 | $550 | $2,639,026 |
| Strategy84filter | NQ | 0.87 | 2 | $163 | $633,197 | 9 | $536 | $2,853,444 |
| CHAuthorityVWAP_Simple_Fixed | NQ | 0.98 | 3 | $166 | $589,265 | 13 | $536 | $2,541,309 |
| AutoStrategy98 | ES | 0.67 | 5 | $107 | $551,850 | 30 | $470 | $3,312,623 |
| keyed 210A | NQ | 0.74 | 2 | $175 | $819,059 | 7 | $449 | $2,873,073 |
| Strategy30 | ES | 0.49 | 4 | $112 | $792,742 | 21 | $436 | $4,161,172 |
| Strategy3 | NQ | 0.74 | 1 | $203 | $873,820 | 3 | $423 | $2,629,374 |
| keyed 115 | ES | 0.71 | 2 | $147 | $717,986 | 7 | $387 | $2,519,719 |
| keyed 210B | NQ | 0.68 | 1 | $112 | $526,711 | 5 | $385 | $2,641,895 |
| Strategy7202122 | ES | 0.59 | 2 | $129 | $743,250 | 8 | $374 | $2,974,179 |
| Strategy56 | ES | 0.74 | 3 | $110 | $522,116 | 12 | $332 | $2,090,355 |
| Strategy60 | ES | 0.71 | 2 | $137 | $666,066 | 6 | $316 | $2,000,521 |
| AutoStrategy79 | NQ | 0.55 | 3 | $113 | $721,413 | 11 | $313 | $2,645,222 |
| Strategy87 | NQ | 0.82 | 5 | $71 | $304,289 | 30 | $305 | $1,773,641 |
| Strategy6_B_Enhanced | NQ | 0.71 | 1 | $95 | $422,191 | 4 | $271 | $1,688,479 |
| Strategy15c_Enhanced | NQ | 0.35 | 3 | $86 | $866,598 | 12 | $256 | $3,465,245 |
| Strategy42_A_Enhanced | NQ | 0.52 | 3 | $79 | $534,283 | 13 | $256 | $2,318,069 |
| Strategy9 | NQ | 0.53 | 1 | $99 | $595,016 | 3 | $222 | $1,788,426 |
| Strategy43 | NQ | 0.39 | 1 | $59 | $482,833 | 5 | $205 | $2,416,093 |
| keyed 134 | NQ | 0.59 | 2 | $76 | $442,660 | 7 | $194 | $1,550,161 |
| Strategy43 | ES | 0.37 | 2 | $64 | $585,579 | 8 | $188 | $2,344,626 |
| Strategy3_D_Enhanced | ES | 0.51 | 1 | $65 | $399,156 | 4 | $187 | $1,599,961 |
| Strategy7202122 | NQ | 0.40 | 1 | $88 | $688,764 | 3 | $187 | $2,067,275 |
| Strategy28 | ES | 0.40 | 2 | $69 | $600,171 | 7 | $181 | $2,101,134 |
| Strategy56 | NQ | 0.55 | 1 | $50 | $287,733 | 5 | $169 | $1,440,332 |
| Strategy9 | ES | 0.49 | 1 | $50 | $321,385 | 5 | $169 | $1,609,981 |
| Strategy13 | ES | 0.37 | 1 | $49 | $414,044 | 5 | $167 | $2,075,866 |
| keyed 2 Enhanced | NQ | 1.21 | 2 | $46 | $129,542 | 9 | $150 | $584,386 |
| keyed 159 | NQ | 0.69 | 1 | $53 | $240,742 | 4 | $149 | $954,702 |
| Strategy50d | ES | 0.58 | 3 | $38 | $222,902 | 16 | $148 | $1,188,639 |
| Strategy11 | ES | 0.36 | 1 | $42 | $365,197 | 5 | $143 | $1,829,014 |
| Strategy29 | ES | 0.34 | 2 | $63 | $644,410 | 6 | $142 | $1,934,155 |
| keyed 5 Enhanced | ES | 0.53 | 2 | $50 | $321,092 | 7 | $128 | $1,124,209 |
| Strategy64c | NQ | 0.58 | 2 | $44 | $261,855 | 7 | $117 | $914,737 |
| Strategy49 | ES | 0.41 | 2 | $34 | $286,942 | 9 | $111 | $1,293,929 |
| Strategy50d | NQ | 0.45 | 2 | $38 | $292,543 | 7 | $96 | $1,024,424 |
| AutoStrategy79 | ES | 0.30 | 1 | $26 | $277,180 | 4 | $74 | $1,109,418 |
| Strategy45 | NQ | 0.23 | 2 | $32 | $485,140 | 6 | $71 | $1,455,369 |
| Strategy3 | ES | 0.31 | 1 | $46 | $469,624 | 2 | $67 | $940,380 |
| Strategy84filter | ES | 0.37 | 1 | $19 | $168,228 | 5 | $66 | $841,639 |
| Strategy56c | NQ | 0.40 | 1 | $46 | $365,312 | 2 | $66 | $730,727 |
| CHAuthorityVWAP_Simple_Fixed | ES | 0.34 | 2 | $20 | $204,728 | 7 | $52 | $715,804 |
| Strategy57 | ES | 0.42 | 2 | $20 | $162,553 | 7 | $51 | $567,667 |
| keyed 134 | ES | 0.33 | 2 | $20 | $208,285 | 6 | $43 | $624,926 |
| Strategy32 | ES | 0.19 | 2 | $19 | $341,062 | 6 | $42 | $1,023,183 |
| Strategy64c | ES | 0.34 | 2 | $13 | $138,164 | 7 | $35 | $482,684 |
| Strategy63e | NQ | 0.67 | 1 | $7 | $34,908 | 5 | $27 | $174,850 |
| Strategy6_B_Enhanced | ES | 0.26 | 1 | $16 | $188,384 | 2 | $24 | $376,915 |
| AutoStrategy63 | NQ | 0.15 | 1 | $10 | $218,835 | 3 | $23 | $656,642 |
| Strategy41 | ES | 0.40 | 1 | $7 | $54,854 | 4 | $20 | $220,508 |
| Strategy2 | ES | 0.12 | 1 | $9 | $230,368 | 3 | $18 | $691,231 |
| Strategy87 | ES | 0.24 | 2 | $5 | $71,470 | 7 | $13 | $249,669 |
| Strategy31 | ES | 0.07 | 1 | $7 | $322,962 | 1 | $7 | $322,962 |
| Strategy41 | NQ | 0.18 | 1 | $6 | $99,340 | 1 | $6 | $99,340 |
| Strategy63e | ES | 0.30 | 1 | $2 | $18,283 | 4 | $5 | $72,889 |
| keyed 2 Enhanced | ES | 0.25 | 1 | $3 | $34,343 | 2 | $4 | $68,765 |
| Strategy50g1 | ES | 0.09 | 1 | $2 | $69,536 | 2 | $3 | $139,145 |

## MNQ and MES

| Size rule | Class-markets | Sum of the single capitals | Book: net a day | Sharpe | Before 2024: net a day (Sharpe) | Since 2024: net a day (Sharpe) | Book: capital at 0.5% a day | Largest drawdown | Mean (largest) correlation of days | Most contracts at one moment, long plus short |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 90% of the Sharpe ratio kept | 93 | $9,173,600 | $1,824 | 1.94 | $601 (1.12) | $3,807 (2.82) | $2,982,117 | $163,282 | 0.07 (0.89) | MNQ 103 (net 98), MES 86 (net 82) |
| two thirds kept | 93 | $50,804,751 | $7,851 | 1.48 | $1,151 (0.38) | $18,717 (2.46) | $16,861,549 | $1,160,156 | 0.07 (0.88) | MNQ 623 (net 609), MES 514 (net 502) |
| within the participation limit, each class-market at the smaller of its limit size and its most profitable size | 12 | $284,440 | $31 | 0.80 | $0 (0.01) | $81 (1.57) | $122,053 | $11,173 | 0.10 (0.51) | MNQ 3 (net 3), MES 8 (net 8) |
| two thirds kept, cut to the participation limit | 12 | $272,725 | $31 | 0.82 | $0 (0.02) | $80 (1.60) | $119,489 | $10,824 | 0.10 (0.51) | MNQ 3 (net 3), MES 7 (net 7) |
| within the participation limit, the best tested candidate of each class and market for that size | 20 | $717,845 | $105 | 1.03 | $7 (0.10) | $264 (1.96) | $323,448 | $34,831 | 0.08 (0.81) | MNQ 9 (net 9), MES 20 (net 19) |

The last row takes, for every class and market, the candidate of the final comparison that nets most a day at the smaller of the limit's size and its most profitable size (named on the class's page with its settings): keyed 115 MNQ `s2c` (delivered: `s1`) 2 contracts, $49 a day; keyed 115 MES `s1c` (delivered: `s1`) 7 contracts, $17 a day; Strategy42_A_Enhanced MES `s1h` (delivered: `s2`) 6 contracts, $14 a day; Strategy3_D_Enhanced MES `s1h` 1 contract, $9 a day; keyed 159 MNQ `s2c` 2 contracts, $9 a day; Strategy40 MES `s2` 1 contract, $6 a day; Strategy15c_Enhanced MES `s1h` (delivered: `s2`) 2 contracts, $5 a day; keyed 134 MNQ `s1c` 1 contract, $4 a day; Strategy42_A_Enhanced MNQ `reference` (delivered: `s2`) 1 contract, $4 a day; Strategy15c_Enhanced MNQ `s1h` (delivered: `s2`) 1 contract, $2 a day; CHAuthorityVWAP_Simple_Fixed MES `s2` (delivered: `s2a`) 1 contract, $2 a day; CHAuthorityVWAP_Simple_Fixed MNQ `s1c` (delivered: `s2a`) 2 contracts, $1 a day; keyed 159 MES `s1b` (delivered: `s2c`) 5 contracts, $1 a day; keyed 5 Enhanced MES `s1c` (delivered: `s1b`) 2 contracts, $1 a day; and 6 smaller ones.

The micro contracts start later than the minis: the table counts a day before a market's first data, and a day its data lack, as no result. On the days both micro markets have data (from 2021-12-01):

| Size rule | Days | Net a day | Sharpe | Capital at 0.5% a day |
|---|---:|---:|---:|---:|
| 90% of the Sharpe ratio kept | 1,274 | $2,606 | 2.31 | $3,584,166 |
| two thirds kept | 1,274 | $11,932 | 1.87 | $20,231,682 |

| Strategy | Market | Sharpe at one contract | Size (90%) | Net a day | Capital | Size (two thirds) | Net a day | Capital |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| AutoStrategy77 | MNQ | 1.02 | 15 | $164 | $563,418 | 118 | $948 | $4,415,462 |
| AutoStrategy77 | MES | 1.39 | 16 | $143 | $360,107 | 124 | $814 | $2,777,352 |
| Strategy40 | MNQ | 0.95 | 14 | $120 | $444,041 | 97 | $594 | $2,983,170 |
| AIStrategy9LongandShort | MNQ | 0.94 | 6 | $109 | $406,315 | 39 | $523 | $2,638,545 |
| Strategy41a | MNQ | 0.65 | 14 | $86 | $466,296 | 106 | $485 | $3,540,687 |
| Strategy43 | MNQ | 1.09 | 5 | $84 | $273,014 | 26 | $328 | $1,421,282 |
| Strategy26 | MNQ | 0.91 | 6 | $66 | $255,558 | 35 | $285 | $1,492,201 |
| Strategy50c1 | MES | 0.83 | 14 | $48 | $203,422 | 104 | $261 | $1,493,812 |
| AutoStrategy93 | MNQ | 1.17 | 4 | $49 | $146,287 | 25 | $229 | $922,158 |
| Strategy26 | MES | 0.99 | 6 | $44 | $156,744 | 37 | $202 | $966,403 |
| keyed 115 | MNQ | 1.39 | 2 | $53 | $129,326 | 10 | $194 | $649,987 |
| Strategy66a | MNQ | 0.76 | 6 | $43 | $199,477 | 36 | $191 | $1,198,952 |
| Strategy24 | MES | 0.99 | 5 | $38 | $134,286 | 32 | $180 | $859,499 |
| Strategy1 | MNQ | 0.90 | 3 | $47 | $181,087 | 15 | $173 | $908,370 |
| Strategy15c_Enhanced | MES | 0.70 | 9 | $34 | $172,214 | 61 | $171 | $1,162,136 |
| AutoStrategy98 | MNQ | 1.03 | 6 | $37 | $125,744 | 36 | $165 | $753,364 |
| AIStrategy9LongandShort | MES | 0.80 | 4 | $38 | $167,441 | 23 | $162 | $962,859 |
| Strategy66a | MES | 0.78 | 7 | $34 | $152,914 | 45 | $161 | $981,032 |
| Strategy32 | MNQ | 0.65 | 5 | $36 | $191,974 | 30 | $158 | $1,149,438 |
| Strategy40 | MES | 0.86 | 7 | $38 | $155,146 | 40 | $155 | $851,402 |
| AutoStrategy | MNQ | 0.64 | 4 | $37 | $201,981 | 22 | $149 | $1,111,431 |
| AutoStrategy | MES | 0.72 | 5 | $33 | $161,686 | 30 | $148 | $969,933 |
| Strategy50c1 | MNQ | 0.67 | 7 | $29 | $150,548 | 48 | $145 | $1,028,403 |
| Strategy11 | MNQ | 0.84 | 2 | $35 | $142,276 | 11 | $139 | $785,020 |
| Strategy2 | MNQ | 0.78 | 4 | $34 | $155,493 | 20 | $128 | $778,742 |
| AutoStrategy93 | MES | 1.05 | 5 | $29 | $97,421 | 28 | $121 | $544,113 |
| Strategy45 | MES | 0.99 | 8 | $23 | $82,867 | 54 | $116 | $556,830 |
| Strategy95 | MNQ | 0.39 | 5 | $24 | $213,884 | 32 | $113 | $1,368,950 |
| Strategy60 | MNQ | 1.13 | 2 | $40 | $122,743 | 7 | $107 | $430,446 |
| Strategy3_D_Enhanced | MNQ | 0.88 | 2 | $39 | $152,848 | 6 | $90 | $459,936 |
| Strategy13 | MNQ | 0.64 | 2 | $28 | $152,546 | 7 | $72 | $535,529 |
| AutoStrategy98 | MES | 0.87 | 5 | $15 | $59,515 | 29 | $63 | $345,763 |
| Strategy30 | MES | 0.64 | 4 | $15 | $83,109 | 22 | $62 | $456,797 |
| Strategy84filter | MNQ | 0.75 | 2 | $14 | $65,015 | 11 | $58 | $357,977 |
| Strategy42_A_Enhanced | MES | 0.76 | 6 | $13 | $59,808 | 34 | $54 | $339,378 |
| Strategy49 | MNQ | 0.66 | 3 | $15 | $81,070 | 13 | $49 | $350,922 |
| Strategy56 | MES | 0.92 | 3 | $15 | $58,086 | 12 | $45 | $232,601 |
| Strategy24 | MNQ | 0.43 | 2 | $12 | $97,580 | 10 | $45 | $487,940 |
| CHAuthorityVWAP_Simple_Fixed | MNQ | 0.79 | 3 | $13 | $59,525 | 13 | $43 | $257,015 |
| Strategy3 | MNQ | 0.68 | 1 | $19 | $89,063 | 3 | $42 | $267,804 |
| Strategy31 | MNQ | 0.78 | 1 | $15 | $61,667 | 4 | $42 | $247,188 |
| keyed 210A | MNQ | 0.69 | 2 | $16 | $82,214 | 6 | $38 | $246,974 |
| Strategy9 | MES | 0.76 | 2 | $15 | $70,353 | 6 | $35 | $211,449 |
| keyed 210B | MNQ | 0.61 | 1 | $10 | $53,348 | 5 | $35 | $267,534 |
| Strategy15c_Enhanced | MNQ | 0.37 | 3 | $9 | $87,875 | 15 | $35 | $438,896 |
| Strategy42_A_Enhanced | MNQ | 0.52 | 3 | $8 | $53,829 | 16 | $32 | $287,396 |
| Strategy60 | MES | 0.72 | 1 | $9 | $37,825 | 5 | $29 | $189,451 |
| Strategy28 | MNQ | 0.38 | 2 | $13 | $115,723 | 6 | $28 | $347,203 |
| Strategy3_D_Enhanced | MES | 0.66 | 1 | $9 | $45,632 | 4 | $27 | $182,985 |
| Strategy30 | MNQ | 0.38 | 2 | $8 | $70,830 | 9 | $26 | $318,769 |
| Strategy6_B_Enhanced | MNQ | 0.62 | 1 | $8 | $42,841 | 4 | $24 | $171,390 |
| Strategy41a | MES | 0.27 | 3 | $6 | $75,416 | 16 | $23 | $402,967 |
| AutoStrategy63 | MNQ | 0.44 | 3 | $6 | $46,569 | 15 | $22 | $232,660 |
| Strategy57 | MNQ | 0.64 | 2 | $6 | $31,500 | 10 | $22 | $157,292 |
| Strategy50d | MES | 0.69 | 3 | $5 | $24,900 | 15 | $18 | $124,495 |
| Strategy32 | MES | 0.43 | 2 | $5 | $38,706 | 10 | $18 | $193,511 |
| keyed 159 | MNQ | 0.68 | 1 | $5 | $24,252 | 5 | $18 | $120,717 |
| keyed 134 | MNQ | 0.52 | 2 | $7 | $44,935 | 7 | $18 | $157,326 |
| Strategy9 | MNQ | 0.41 | 1 | $8 | $60,814 | 3 | $17 | $182,787 |
| Strategy45 | MNQ | 0.32 | 2 | $5 | $48,820 | 10 | $17 | $244,115 |
| CHAuthorityVWAP_Simple_Fixed | MES | 0.59 | 2 | $4 | $23,835 | 10 | $15 | $118,715 |
| Strategy56c | MNQ | 0.59 | 1 | $7 | $35,967 | 3 | $14 | $107,966 |
| Strategy64c | MNQ | 0.54 | 2 | $4 | $26,525 | 9 | $14 | $119,150 |
| Strategy2 | MES | 0.37 | 2 | $5 | $49,363 | 7 | $14 | $172,804 |
| Strategy7202122 | MES | 0.41 | 1 | $5 | $42,640 | 3 | $12 | $127,955 |
| Strategy84filter | MES | 0.50 | 2 | $5 | $37,997 | 6 | $12 | $114,023 |
| Strategy29 | MNQ | 0.26 | 1 | $5 | $63,254 | 3 | $11 | $189,871 |
| Strategy50d | MNQ | 0.43 | 2 | $4 | $29,776 | 8 | $11 | $119,146 |
| Strategy87 | MNQ | 0.59 | 3 | $3 | $14,502 | 17 | $10 | $81,957 |
| keyed 2 Enhanced | MNQ | 0.95 | 2 | $4 | $13,236 | 7 | $9 | $46,516 |
| Strategy29 | MES | 0.28 | 1 | $3 | $38,547 | 4 | $9 | $154,290 |
| keyed 5 Enhanced | MES | 0.50 | 1 | $3 | $18,136 | 4 | $8 | $72,554 |
| Strategy56 | MNQ | 0.36 | 1 | $3 | $28,787 | 3 | $7 | $86,404 |
| keyed 115 | MES | 0.32 | 1 | $4 | $40,755 | 2 | $6 | $81,611 |
| Strategy49 | MES | 0.33 | 1 | $2 | $16,467 | 5 | $6 | $82,436 |
| Strategy43 | MES | 0.25 | 1 | $3 | $33,274 | 3 | $6 | $99,901 |
| Strategy41 | MES | 0.70 | 2 | $2 | $11,884 | 5 | $4 | $29,884 |
| Strategy11 | MES | 0.19 | 1 | $2 | $40,761 | 2 | $4 | $81,577 |
| Strategy63e | MNQ | 0.55 | 2 | $1 | $7,079 | 6 | $2 | $21,190 |
| Strategy13 | MES | 0.13 | 1 | $2 | $45,401 | 1 | $2 | $45,401 |
| AutoStrategy63 | MES | 0.16 | 1 | $1 | $19,538 | 2 | $2 | $39,082 |
| Strategy57 | MES | 0.26 | 1 | $1 | $8,194 | 3 | $1 | $24,566 |
| Strategy87 | MES | 0.28 | 2 | $1 | $7,053 | 6 | $1 | $21,170 |
| Strategy7202122 | MNQ | 0.05 | 1 | $1 | $70,551 | 1 | $1 | $70,551 |
| AutoStrategy79 | MNQ | 0.07 | 1 | $1 | $44,401 | 1 | $1 | $44,401 |
| Strategy41 | MNQ | 0.18 | 1 | $1 | $9,973 | 2 | $1 | $19,990 |
| AutoStrategy79 | MES | 0.06 | 1 | $1 | $25,238 | 1 | $1 | $25,238 |
| Strategy50g1 | MES | 0.13 | 1 | $0 | $7,103 | 2 | $0 | $14,218 |
| keyed 134 | MES | 0.09 | 1 | $0 | $11,711 | 1 | $0 | $11,711 |
| Strategy6_B_Enhanced | MES | 0.03 | 1 | $0 | $21,205 | 1 | $0 | $21,205 |
| Strategy28 | MES | 0.01 | 1 | $0 | $34,941 | 1 | $0 | $34,941 |
| keyed 2 Enhanced | MES | 0.11 | 1 | $0 | $3,474 | 1 | $0 | $3,474 |
| Strategy63e | MES | 0.08 | 1 | $0 | $2,106 | 1 | $0 | $2,106 |

## What the method earned in years it had not seen

Everything above and below uses settings chosen on the same history. This section does not: for every class the search of its first grid was repeated a year at a time, settings chosen from the earlier years of NQ and ES and read in the
following year (2021 to 2026-11-13; optimizer runs with Standard fills and approximate costs). Each class-market's daily result is divided by the market's average daily range, so that every one counts the same in every year, and the series
are added up with equal weights, one contract of each, no sizes. The author's set-ups and the final choices are read on the same days. The classes came into this folder in the order of an earlier back-test's Sharpe ratio after publication, which
flatters the author's set-ups (and, less, the walk-forward) of the first classes delivered.

| Classes | Market | Class-markets | Walk-forward: Sharpe ratio of the book (mean of the single ones) | The author's set-ups, where they are a set of the grid | Final choices (in sample) | Walk-forward book by year |
|---|---|---:|---:|---:|---:|---|
| author's classes | NQ | 45 | **0.71** (0.20) | 1.20 (0.43; 42 class-markets) | 2.06 (0.69) | 2021 1.49, 2022 0.46, 2023 0.87, 2024 0.71, 2025 0.45, 2026 0.31 |
| author's classes | ES | 45 | **−0.40** (−0.09) | 0.02 (0.03; 42 class-markets) | 1.10 (0.41) | 2021 0.20, 2022 −0.41, 2023 −0.80, 2024 −0.17, 2025 −0.03, 2026 −1.28 |
| author's classes | NQ and ES | 90 | **0.16** (0.06) | 0.68 (0.23; 84 class-markets) | 1.68 (0.55) | 2021 0.91, 2022 0.02, 2023 0.04, 2024 0.27, 2025 0.22, 2026 −0.48 |
| all delivered | NQ | 53 | **0.72** (0.16) | 1.01 (0.29; 49 class-markets) | 2.07 (0.65) | 2021 1.33, 2022 0.55, 2023 0.85, 2024 0.70, 2025 0.55, 2026 0.41 |
| all delivered | ES | 53 | **−0.52** (−0.20) | −0.39 (−0.22; 49 class-markets) | 1.07 (0.30) | 2021 −0.10, 2022 −0.48, 2023 −1.07, 2024 −0.32, 2025 −0.03, 2026 −1.14 |
| all delivered | NQ and ES | 106 | **0.10** (−0.02) | 0.36 (0.04; 98 class-markets) | 1.67 (0.48) | 2021 0.65, 2022 0.03, 2023 −0.12, 2024 0.19, 2025 0.27, 2026 −0.36 |

**Side by side.** The author's settings and the optimized ones of a class take partly different trades (mean correlation of their daily results in the walk-forward: NQ 0.31, ES 0.31). With every series scaled to the same risk, half of it in each, the walk-forward book of the author's classes has a Sharpe ratio of 1.25 on NQ (0.72 the walk-forward sets alone, 1.62 the author's set-ups alone); −0.13 on ES (−0.32 the walk-forward sets alone, 0.12 the author's set-ups alone). Running both versions side by side therefore adds contracts that do not all trade at the same time; where it also adds risk-adjusted return (NQ) it is worth doing.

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
| 1 minute | keeps 90% of the one-contract Sharpe ratio | 81 of 106 | $7,880 | 1.78 | $15,577, 2.58 | $726,702 | $14.04 million | 28% |
| 1 minute | keeps two thirds of it | 81 of 106 | $9,599 | 1.58 | $19,785, 2.40 | $1,158,242 | $19.23 million | 38% |
| 1 minute | has the most net profit a day | 81 of 106 | $10,160 | 1.28 | $23,052, 2.17 | $1,718,088 | $25.12 million | 50% |
| 3 minutes | keeps 90% of the one-contract Sharpe ratio | 85 of 106 | $19,686 | 1.63 | $40,648, 2.51 | $2,241,001 | $38.25 million | 76% |
| 3 minutes | keeps two thirds of it | 85 of 106 | $26,784 | 1.41 | $55,476, 2.20 | $3,161,358 | $60.47 million | 121% |
| 3 minutes | has the most net profit a day | 87 of 106 | $28,197 | 1.13 | $64,096, 1.97 | $5,013,319 | $79.04 million | 158% |
| 10 minutes | keeps 90% of the one-contract Sharpe ratio | 86 of 106 | $34,721 | 1.79 | $70,783, 2.70 | $3,389,930 | $61.59 million | 123% |
| 10 minutes | keeps two thirds of it | 86 of 106 | $53,741 | 1.33 | $114,272, 2.13 | $7,566,938 | $128.15 million | 256% |
| 10 minutes | has the most net profit a day | 88 of 106 | $55,282 | 1.25 | $122,075, 2.07 | $8,022,297 | $140.23 million | 280% |

Per position, orders worked over 10 minutes (net result a day, the Sharpe ratio in brackets):

| Strategy | Market | Version | One contract | Last size with exits on time | Keeps 90% of the Sharpe | Keeps two thirds | Most net a day |
|---|---|---|---|---|---:|---:|---:|
| AIStrategy9LongandShort | ES | `s2` | $98 (0.85; 0.2% late) | 50 (75: 21% late) | 8: $715 (0.78) | 50: $3,080 (0.59) | 50: $3,080 (0.59) |
| AutoStrategy77 | ES | `s1` | $81 (1.29; 0.2% late) | 50 (75: 16% late) | 30: $2,056 (1.17) | 50: $2,482 (1.00) | 50: $2,482 (1.00) |
| AutoStrategy | ES | `s1b` | $67 (0.76; 0.0% late) | 50 (75: 22% late) | 25: $1,509 (0.70) | 50: $2,400 (0.59) | 50: $2,400 (0.59) |
| Strategy3_D_Enhanced | NQ | `s1h` | $204 (0.86; 0.0% late) | 100 (end of the ladder) | 4: $746 (0.79) | 12: $1,656 (0.59) | 20: $2,163 (0.47) |
| Strategy40 | ES | `s2` | $47 (0.72; 0.0% late) | 50 (75: 10% late) | 40: $1,570 (0.65) | 50: $1,921 (0.64) | 50: $1,921 (0.64) |
| Strategy66a | ES | `s2` | $51 (0.86; 0.0% late) | 50 (75: 18% late) | 12: $547 (0.78) | 50: $1,648 (0.66) | 50: $1,648 (0.66) |
| Strategy45 | ES | `s2` | $36 (1.10; 0.0% late) | 50 (75: 26% late) | 50: $1,610 (1.07) | 50: $1,610 (1.07) | 50: $1,610 (1.07) |
| Strategy15c_Enhanced | ES | `s2` | $41 (0.80; 0.0% late) | 50 (75: 26% late) | 6: $220 (0.72) | 50: $1,609 (0.63) | 50: $1,609 (0.63) |
| Strategy26 | ES | `s1b` | $46 (0.62; 0.0% late) | 50 (75: 20% late) | 8: $340 (0.58) | 50: $1,524 (0.49) | 50: $1,524 (0.49) |
| Strategy42_A_Enhanced | ES | `s2` | $34 (1.22; 0.0% late) | 50 (75: 35% late) | 40: $1,212 (1.11) | 50: $1,484 (1.09) | 50: $1,484 (1.09) |
| Strategy13 | ES | `s2` | $46 (0.35; 0.1% late) | 50 (75: 18% late) | 6: $257 (0.33) | 50: $1,414 (0.24) | 50: $1,414 (0.24) |
| AIStrategy9LongandShort | NQ | `s2` | $191 (0.92; 1.0% late) | 8 (10: 16% late) | 8: $1,372 (0.85) | 8: $1,372 (0.85) | 8: $1,372 (0.85) |
| Strategy43 | ES | `s2` | $30 (0.33; 0.2% late) | 50 (75: 24% late) | 50: $1,314 (0.33) | 50: $1,314 (0.33) | 50: $1,314 (0.33) |
| Strategy11 | ES | `s1` | $36 (0.32; 0.0% late) | 50 (75: 20% late) | 1: $36 (0.32) | 50: $1,214 (0.24) | 50: $1,214 (0.24) |
| Strategy9 | ES | `s1` | $42 (0.42; 0.0% late) | 50 (75: 20% late) | 2: $78 (0.39) | 50: $1,185 (0.29) | 50: $1,185 (0.29) |
| Strategy29 | ES | `s2` | $29 (0.29; 0.0% late) | 50 (75: 25% late) | 20: $563 (0.29) | 50: $1,182 (0.25) | 50: $1,182 (0.25) |
| keyed 115 | NQ | `s1` | $257 (1.31; 0.6% late) | 6 (8 not priced) | 2: $489 (1.25) | 6: $1,174 (1.00) | 6: $1,174 (1.00) |
| Strategy28 | ES | `s2` | $33 (0.35; 0.1% late) | 50 (75: 22% late) | 10: $298 (0.32) | 50: $1,172 (0.28) | 50: $1,172 (0.28) |
| Strategy60 | NQ | `s2` | $198 (1.07; 2.2% late) | 6 (8: 13% late) | 6: $1,056 (0.97) | 6: $1,056 (0.97) | 6: $1,056 (0.97) |
| Strategy31 | NQ | `s1b` | $171 (0.91; 1.9% late) | 6 (8: 13% late) | 6: $1,035 (0.96) | 6: $1,035 (0.96) | 6: $1,035 (0.96) |
| Strategy60 | ES | `s2` | $73 (0.70; 0.1% late) | 30 (40: 10% late) | 6: $396 (0.64) | 15: $786 (0.51) | 30: $1,023 (0.34) |
| Strategy3 | NQ | `s1b` | $194 (0.72; 1.9% late) | 6 (8 not priced) | 3: $524 (0.66) | 6: $1,000 (0.65) | 6: $1,000 (0.65) |
| AutoStrategy77 | NQ | `s1` | $136 (1.16; 1.1% late) | 8 (10: 17% late) | 8: $968 (1.11) | 8: $968 (1.11) | 8: $968 (1.11) |
| keyed 159 | NQ | `s2c` | $56 (0.74; 0.0% late) | 75 (100: 17% late) | 10: $460 (0.67) | 20: $718 (0.52) | 40: $887 (0.32) |
| Strategy11 | NQ | `s1` | $160 (0.74; 0.5% late) | 6 (8: 14% late) | 6: $848 (0.67) | 6: $848 (0.67) | 6: $848 (0.67) |
| Strategy13 | NQ | `s2` | $156 (0.68; 0.5% late) | 6 (8: 13% late) | 6: $841 (0.63) | 6: $841 (0.63) | 6: $841 (0.63) |
| Strategy50c1 | ES | `s2` | $21 (0.56; 0.5% late) | 40 (50: 12% late) | 40: $811 (0.53) | 40: $811 (0.53) | 40: $811 (0.53) |
| Strategy40 | NQ | `s2` | $90 (0.94; 0.9% late) | 10 (12: 10% late) | 10: $810 (0.87) | 10: $810 (0.87) | 10: $810 (0.87) |
| Strategy30 | ES | `s2` | $27 (0.44; 0.3% late) | 50 (75: 24% late) | 20: $488 (0.41) | 40: $707 (0.33) | 50: $749 (0.29) |
| Strategy1 | NQ | `s1` | $133 (0.75; 0.6% late) | 6 (8: 14% late) | 6: $712 (0.70) | 6: $712 (0.70) | 6: $712 (0.70) |
| keyed 134 | NQ | `s1c` | $40 (0.58; 0.2% late) | 100 (end of the ladder) | 8: $284 (0.54) | 20: $539 (0.41) | 40: $703 (0.27) |
| Strategy7202122 | ES | `s2` | $62 (0.53; 0.0% late) | 50 (75: 21% late) | 3: $169 (0.49) | 12: $488 (0.36) | 25: $659 (0.24) |
| Strategy32 | NQ | author's settings | $84 (0.87; 0.6% late) | 8 (10: 14% late) | 8: $639 (0.86) | 8: $639 (0.86) | 8: $639 (0.86) |
| Strategy3_D_Enhanced | ES | `s1h` | $64 (0.51; 0.0% late) | 100 (end of the ladder) | 4: $237 (0.47) | 12: $511 (0.34) | 20: $626 (0.25) |
| Strategy29 | NQ | `s2` | $119 (0.61; 1.1% late) | 6 (8: 16% late) | 4: $437 (0.57) | 6: $617 (0.54) | 6: $617 (0.54) |
| Strategy66a | NQ | `s2` | $86 (0.88; 0.5% late) | 6 (8: 13% late) | 6: $508 (0.90) | 6: $508 (0.90) | 6: $508 (0.90) |
| Strategy28 | NQ | `s2` | $85 (0.50; 0.8% late) | 6 (8: 13% late) | 6: $493 (0.49) | 6: $493 (0.49) | 6: $493 (0.49) |
| keyed 210B | NQ | `s2` | $99 (0.61; 0.6% late) | 6 (8: 13% late) | 3: $273 (0.56) | 6: $461 (0.47) | 6: $461 (0.47) |
| Strategy50c1 | NQ | `s2` | $44 (0.69; 1.4% late) | 10 (12: 12% late) | 10: $455 (0.71) | 10: $455 (0.71) | 10: $455 (0.71) |
| CHAuthorityVWAP_Simple_Fixed | NQ | `s2a` | $60 (1.00; 0.6% late) | 8 (10: 15% late) | 8: $449 (0.96) | 8: $449 (0.96) | 8: $449 (0.96) |
| keyed 210A | NQ | `s2` | $93 (0.74; 0.6% late) | 6 (8: 14% late) | 3: $259 (0.70) | 6: $441 (0.60) | 6: $441 (0.60) |
| Strategy2 | NQ | `s1b` | $101 (0.89; 0.9% late) | 5 (6: 10% late) | 4: $352 (0.80) | 5: $436 (0.80) | 5: $436 (0.80) |
| AutoStrategy | NQ | `s1b` | $101 (0.67; 0.6% late) | 5 (6: 11% late) | 2: $191 (0.63) | 5: $420 (0.56) | 5: $420 (0.56) |
| Strategy26 | NQ | `s1b` | $90 (0.70; 0.9% late) | 6 (8: 14% late) | 3: $243 (0.64) | 6: $404 (0.54) | 6: $404 (0.54) |
| AutoStrategy93 | NQ | `s1` | $132 (1.17; 1.0% late) | 3 (4: 13% late) | 3: $379 (1.13) | 3: $379 (1.13) | 3: $379 (1.13) |
| Strategy30 | NQ | `s2` | $80 (0.69; 1.7% late) | 5 (6: 12% late) | 5: $378 (0.67) | 5: $378 (0.67) | 5: $378 (0.67) |
| Strategy6_B_Enhanced | NQ | `s1h` | $89 (0.67; 0.9% late) | 5 (6: 11% late) | 3: $241 (0.61) | 5: $359 (0.55) | 5: $359 (0.55) |
| Strategy41a | ES | `s1` | $23 (0.34; 0.0% late) | 25 (30: 10% late) | 15: $346 (0.35) | 15: $346 (0.35) | 15: $346 (0.35) |
| keyed 115 | ES | `s1` | $77 (0.69; 0.0% late) | 6 (8 not priced) | 2: $148 (0.67) | 6: $329 (0.50) | 6: $329 (0.50) |
| Strategy56 | ES | `s2` | $40 (0.74; 0.0% late) | 10 (12: 13% late) | 3: $111 (0.68) | 10: $320 (0.59) | 10: $320 (0.59) |
| Strategy32 | ES | author's settings | $10 (0.18; 0.0% late) | 50 (75: 14% late) | 10: $95 (0.18) | 50: $318 (0.12) | 50: $318 (0.12) |
| Strategy41a | NQ | `s1` | $61 (0.61; 0.0% late) | 5 (6 not priced) | 5: $311 (0.63) | 5: $311 (0.63) | 5: $311 (0.63) |
| AutoStrategy79 | NQ | `s2` | $39 (0.52; 0.0% late) | 8 (10: 19% late) | 8: $311 (0.52) | 8: $311 (0.52) | 8: $311 (0.52) |
| Strategy84filter | NQ | `s2` | $82 (0.83; 4.3% late) | 4 (5: 12% late) | 4: $306 (0.82) | 4: $306 (0.82) | 4: $306 (0.82) |
| Strategy49 | ES | `s2` | $21 (0.47; 0.2% late) | 12 (15: 12% late) | 12: $262 (0.50) | 12: $262 (0.50) | 12: $262 (0.50) |
| AutoStrategy98 | ES | `s1b` | $24 (0.70; 0.0% late) | 12 (15: 14% late) | 12: $261 (0.64) | 12: $261 (0.64) | 12: $261 (0.64) |
| Strategy24 | NQ | `s1` | $96 (0.62; 0.6% late) | 3 (4 not priced) | 2: $176 (0.58) | 3: $247 (0.54) | 3: $247 (0.54) |
| Strategy9 | NQ | `s1` | $90 (0.49; 1.3% late) | 6 (8: 13% late) | 1: $90 (0.49) | 3: $188 (0.36) | 6: $245 (0.24) |
| Strategy15c_Enhanced | NQ | `s2` | $40 (0.44; 1.0% late) | 6 (8: 12% late) | 6: $239 (0.45) | 6: $239 (0.45) | 6: $239 (0.45) |
| CHAuthorityVWAP_Simple_Fixed | ES | `s2a` | $10 (0.32; 0.2% late) | 30 (40: 10% late) | 12: $107 (0.30) | 30: $214 (0.24) | 30: $214 (0.24) |
| Strategy49 | NQ | `s2` | $70 (0.84; 1.2% late) | 3 (4: 13% late) | 3: $206 (0.82) | 3: $206 (0.82) | 3: $206 (0.82) |
| AutoStrategy79 | ES | `s2` | $28 (0.32; 0.0% late) | 8 (10 not priced) | 5: $124 (0.29) | 8: $187 (0.27) | 8: $187 (0.27) |
| AutoStrategy98 | NQ | `s1b` | $63 (0.96; 0.5% late) | 3 (4: 15% late) | 3: $184 (0.95) | 3: $184 (0.95) | 3: $184 (0.95) |
| Strategy7202122 | NQ | `s2` | $74 (0.35; 1.2% late) | 6 (8: 14% late) | 2: $137 (0.33) | 3: $156 (0.25) | 4: $169 (0.21) |
| Strategy24 | ES | `s1` | $58 (0.76; 0.0% late) | 3 (4 not priced) | 3: $169 (0.74) | 3: $169 (0.74) | 3: $169 (0.74) |
| AutoStrategy93 | ES | `s1` | $59 (1.02; 0.0% late) | 3 (4 not priced) | 3: $168 (0.96) | 3: $168 (0.96) | 3: $168 (0.96) |
| Strategy84filter | ES | `s2` | $20 (0.38; 0.0% late) | 15 (20: 11% late) | 4: $74 (0.35) | 10: $136 (0.26) | 15: $167 (0.21) |
| Strategy56 | NQ | `s2` | $53 (0.59; 0.3% late) | 3 (4: 12% late) | 3: $162 (0.62) | 3: $162 (0.62) | 3: $162 (0.62) |
| Strategy95 | NQ | author's settings | $50 (0.39; 1.4% late) | 3 (4 not priced) | 3: $140 (0.37) | 3: $140 (0.37) | 3: $140 (0.37) |
| Strategy3 | ES | `s1b` | $34 (0.23; 0.2% late) | 6 (8 not priced) | 2: $64 (0.22) | 5: $114 (0.15) | 6: $131 (0.15) |
| keyed 2 Enhanced | NQ | `s1b` | $19 (0.99; 0.0% late) | 8 (10: 14% late) | 5: $82 (0.90) | 8: $112 (0.78) | 8: $112 (0.78) |
| Strategy42_A_Enhanced | NQ | `s2` | $19 (0.35; 0.8% late) | 6 (8: 17% late) | 6: $105 (0.33) | 6: $105 (0.33) | 6: $105 (0.33) |
| Strategy64c | ES | `s2` | $6 (0.30; 0.0% late) | 15 (20: 14% late) | 15: $102 (0.32) | 15: $102 (0.32) | 15: $102 (0.32) |
| Strategy45 | NQ | `s2` | $16 (0.22; 0.0% late) | 5 (6: 11% late) | 5: $85 (0.23) | 5: $85 (0.23) | 5: $85 (0.23) |
| Strategy57 | ES | `s2` | $11 (0.41; 0.6% late) | 10 (12: 11% late) | 4: $38 (0.38) | 10: $79 (0.32) | 10: $79 (0.32) |
| Strategy64c | NQ | `s2` | $19 (0.46; 1.8% late) | 3 (4: 14% late) | 3: $66 (0.52) | 3: $66 (0.52) | 3: $66 (0.52) |
| Strategy87 | NQ | author's settings | $15 (0.82; 1.7% late) | 4 (5: 10% late) | 4: $56 (0.78) | 4: $56 (0.78) | 4: $56 (0.78) |
| Strategy57 | NQ | `s2` | $50 (0.92; 8.3% late) | 1 (2: 10% late) | 1: $50 (0.92) | 1: $50 (0.92) | 1: $50 (0.92) |
| keyed 134 | ES | `s1c` | $12 (0.35; 0.0% late) | 100 (end of the ladder) | 2: $22 (0.33) | 4: $33 (0.25) | 6: $42 (0.22) |
| Strategy41 | ES | `s2` | $6 (0.38; 0.0% late) | 3 (4: 15% late) | 3: $20 (0.42) | 3: $20 (0.42) | 3: $20 (0.42) |
| Strategy2 | ES | `s1b` | $7 (0.09; 0.1% late) | 50 (75: 20% late) | 1: $7 (0.09) | 4: $18 (0.06) | 4: $18 (0.06) |
| Strategy63e | NQ | `s2` | $4 (0.47; 1.2% late) | 5 (6: 11% late) | 2: $8 (0.45) | 5: $13 (0.31) | 5: $13 (0.31) |
| Strategy41 | NQ | `s2` | $12 (0.38; 4.4% late) | 1 (2: 34% late) | 1: $12 (0.38) | 1: $12 (0.38) | 1: $12 (0.38) |
| Strategy87 | ES | author's settings | $3 (0.25; 0.0% late) | 25 (30: 12% late) | 3: $8 (0.24) | 4: $8 (0.20) | 15: $12 (0.08) |
| keyed 2 Enhanced | ES | `s1b` | $2 (0.22; 0.0% late) | 50 (75: 26% late) | 3: $7 (0.21) | 4: $7 (0.18) | 4: $7 (0.18) |
| Strategy31 | ES | `s1b` | −$0 (-0.00; 0.0% late) | 30 (40: 12% late) | none | none | 2: $4 (0.02) |
| AutoStrategy63 | NQ | author's settings | $3 (0.04; 2.3% late) | 6 (8: 12% late) | 1: $3 (0.04) | 1: $3 (0.04) | 1: $3 (0.04) |
| Strategy63e | ES | `s2` | −$0 (-0.01; 0.6% late) | 20 (25: 11% late) | none | none | 4: $1 (0.03) |
| AutoStrategy63 | ES | author's settings | −$8 (-0.13; 0.0% late) | 8 (10 not priced) | none | none | none |
| Strategy1 | ES | `s1` | −$25 (-0.26; 0.1% late) | 8 (10 not priced) | none | none | none |
| Strategy43 | NQ | `s2` | not priced | none (1 not priced) | none | none | none |
| Strategy50d | NQ | `s2` | not priced | none (1 not priced) | none | none | none |
| Strategy50d | ES | `s2` | not priced | none (1 not priced) | none | none | none |
| Strategy50g1 | NQ | `s2` | not priced | none (1 not priced) | none | none | none |
| Strategy50g1 | ES | `s2` | not priced | none (1 not priced) | none | none | none |
| Strategy56c | NQ | `s1b` | not priced | none (1 not priced) | none | none | none |
| Strategy56c | ES | `s1b` | −$9 (-0.14; 0.1% late) | 20 (25: 11% late) | none | none | none |
| Strategy6_B_Enhanced | ES | `s1h` | not priced | none (1 not priced) | none | none | none |
| Strategy95 | ES | author's settings | −$1 (-0.30; 0.0% late) | 100 (end of the ladder) | none | none | none |
| keyed 159 | ES | `s2c` | −$17 (-0.45; 0.0% late) | 100 (end of the ladder) | none | none | none |
| keyed 210A | ES | `s2` | −$8 (-0.12; 0.0% late) | 50 (75: 26% late) | none | none | none |
| keyed 5 Enhanced | NQ | `s1b` | not priced | none (1 not priced) | none | none | none |
| keyed 5 Enhanced | ES | `s1b` | not priced | none (1 not priced) | none | none | none |
| keyed 210B | ES | `s2` | −$8 (-0.09; 0.0% late) | 50 (75: 23% late) | none | none | none |
| keyed 130 | NQ | `s1b` | −$3 (-0.16; 0.4% late) | 10 (12: 14% late) | none | none | none |
| keyed 130 | ES | `s1b` | −$6 (-0.58; 0.0% late) | 50 (75: 33% late) | none | none | none |

The single pages of the author's classes (linked from the [README](README.md) and the [catalogue](../CATALOGUE.md)) give, for every class and market, these sizes with the result at each and the share of orders above the participation limit at one contract.
