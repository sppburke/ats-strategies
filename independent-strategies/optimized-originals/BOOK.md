# The optimized ATS strategies as one book

Written 2026-12-01 03:59 Central by the study's generator (`book_page.py`). Every delivered Optimized version (the author's open-source classes and the open-source replicas of the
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
| 90% of the Sharpe ratio kept | 289 | $1,345,316,431 | $253,266 | 0.77 | $158,629 (0.60) | $417,829 (0.99) | $1,046,280,758 | $114,493,428 | 0.05 (1.00) | NQ 1137 (net 1129), ES 1165 (net 1145) |
| two thirds kept | 289 | $2,642,073,167 | $439,101 | 0.93 | $213,861 (0.62) | $830,770 (1.32) | $1,494,608,292 | $133,798,503 | 0.05 (1.00) | NQ 2437 (net 2335), ES 2639 (net 2537) |
| within the participation limit, each class-market at the smaller of its limit size and its most profitable size | 64 | $21,031,400 | $2,997 | 1.24 | $441 (0.23) | $7,441 (2.39) | $7,664,745 | $606,276 | 0.04 (0.79) | NQ 15 (net 15), ES 58 (net 54) |
| two thirds kept, cut to the participation limit | 64 | $19,386,268 | $2,912 | 1.32 | $521 (0.31) | $7,068 (2.46) | $7,014,477 | $485,898 | 0.04 (0.79) | NQ 15 (net 15), ES 49 (net 49) |
| within the participation limit, the best tested candidate of each class and market for that size | 89 | $27,701,641 | $3,931 | 1.21 | $1,124 (0.44) | $8,811 (2.11) | $10,290,903 | $825,722 | 0.04 (0.79) | NQ 17 (net 17), ES 71 (net 63) |

The last row takes, for every class and market, the candidate of the final comparison that nets most a day at the smaller of the limit's size and its most profitable size (named on the class's page with its settings): keyed 115 NQ `s2c` (delivered: `s1c`) 2 contracts, $486 a day; keyed 115 ES `s2c` (delivered: `s1c`) 8 contracts, $360 a day; Strategy3_C_Enhanced ES `s1b` 5 contracts, $207 a day; Strategy61b ES `s1` 2 contracts, $136 a day; Strategy3_A_Enhanced ES `s1h` 5 contracts, $134 a day; Strategy3_C_Enhanced NQ `s1b` 1 contract, $125 a day; Strategy15c_Enhanced ES `s2` 3 contracts, $120 a day; keyed 159 NQ `s2c` 3 contracts, $119 a day; Strategy42_A_Enhanced ES `s1h` (delivered: `s2`) 9 contracts, $119 a day; keyed 134 NQ `s1c` 3 contracts, $106 a day; AIStrategy9LongandShort ES `s1` (delivered: `s2`) 1 contract, $99 a day; Strategy91 ES `reference` (delivered: `s1`) 1 contract, $98 a day; Strategy9_Enhanced ES `s1b` 2 contracts, $91 a day; Strategy3_B_Enhanced ES `s1b` 1 contract, $83 a day; and 75 smaller ones.

**Towards 50 million dollars.** The book at sizes between the two rules (geometric steps from the 90% size to the two-thirds size of every class-market):

| Sizes | Capital at 0.5% a day | Net a day | a year, % of that capital | Sharpe | Net a day since 2024 | Sharpe since 2024 | Largest drawdown, % of the capital |
|---|---:|---:|---:|---:|---:|---:|---:|
| 90% rule | $1,046,280,758 | $253,266 | 6.1% | 0.77 | $417,829 | 0.99 | 10.9% |
| a quarter of the way | $1,083,336,150 | $274,455 | 6.4% | 0.80 | $460,999 | 1.05 | 10.6% |
| half way | $1,157,265,056 | $313,233 | 6.8% | 0.86 | $542,236 | 1.15 | 10.1% |
| three quarters | $1,275,261,008 | $365,309 | 7.2% | 0.91 | $656,652 | 1.24 | 9.5% |
| two-thirds rule | $1,494,608,292 | $439,101 | 7.4% | 0.93 | $830,770 | 1.32 | 9.0% |

The book reaches 50 million at the sizes "90% rule".

**Only where the evidence is strongest** (the class-markets of the author's classes whose walk-forward score in the first search and whose mean score over five neighbouring bar lengths are both at least 0.5, listed in the [README](README.md); chosen with those tests in view, so these figures are still in sample): AutoStrategy77 ES, AutoStrategy77 NQ, AutoStrategy78 NQ, CHAuthorityVWAP_Simple_Fixed ES, Strategy1 NQ, Strategy13 NQ, Strategy25 ES, Strategy25 NQ, Strategy3 NQ, Strategy40 NQ, Strategy57 ES, Strategy57 NQ.

| Sizes | Class-markets | Capital at 0.5% a day | Net a day | a year, % of that capital | Sharpe | Net a day since 2024 | Sharpe since 2024 | Largest drawdown, % of the capital |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 90% rule | 12 | $953,563,140 | $191,674 | 5.1% | 0.64 | $295,414 | 0.79 | 11.9% |
| a quarter of the way | 12 | $955,952,409 | $193,618 | 5.1% | 0.64 | $299,336 | 0.79 | 11.9% |
| half way | 12 | $960,525,926 | $197,244 | 5.2% | 0.65 | $306,513 | 0.81 | 11.8% |
| three quarters | 12 | $967,382,690 | $202,012 | 5.3% | 0.66 | $316,454 | 0.83 | 11.7% |
| two-thirds rule | 12 | $979,066,808 | $208,666 | 5.4% | 0.68 | $330,451 | 0.85 | 11.6% |

| Strategy | Market | Sharpe at one contract | Size (90%) | Net a day | Capital | Size (two thirds) | Net a day | Capital |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy25 | NQ | 0.64 | 150+ | $118,137 | $648,421,694 | 150+ | $118,137 | $648,421,694 |
| Strategy25 | ES | 0.69 | 150+ | $68,514 | $341,716,355 | 150+ | $68,514 | $341,716,355 |
| AutoStrategy83 | NQ | 0.85 | 20 | $5,514 | $22,753,367 | 150+ | $30,655 | $168,555,247 |
| AutoStrategy83 | ES | 0.61 | 29 | $4,075 | $23,614,660 | 150+ | $17,337 | $121,630,757 |
| Strategy91 | NQ | 0.44 | 20 | $2,285 | $18,208,511 | 150+ | $12,961 | $136,906,267 |
| Strategy61b | NQ | 1.17 | 13 | $1,600 | $4,780,380 | 100 | $9,062 | $36,676,859 |
| AutoStrategy77 | ES | 1.26 | 27 | $1,922 | $5,386,389 | 150+ | $8,637 | $29,781,071 |
| Strategy61b | ES | 1.11 | 24 | $1,481 | $4,681,781 | 150+ | $7,300 | $29,129,321 |
| AutoStrategy77 | NQ | 1.09 | 12 | $1,375 | $4,429,146 | 84 | $7,082 | $30,809,232 |
| Strategy95 | NQ | 0.95 | 14 | $1,270 | $4,706,241 | 101 | $6,755 | $33,775,084 |
| Strategy96NQ | NQ | 0.57 | 150+ | $5,634 | $32,796,570 | 150+ | $5,634 | $32,796,570 |
| Strategy40rev | NQ | 0.71 | 7 | $1,090 | $5,415,957 | 44 | $5,090 | $34,060,258 |
| Strategy40rev | ES | 0.72 | 10 | $841 | $4,116,809 | 69 | $4,295 | $28,424,261 |
| Strategy83b | NQ | 1.10 | 14 | $753 | $2,396,428 | 107 | $4,216 | $18,196,096 |
| Strategy39_Enhanced | ES | 0.67 | 15 | $691 | $3,634,353 | 111 | $3,797 | $26,927,048 |
| Strategy15c_Enhanced | ES | 0.81 | 16 | $591 | $2,579,755 | 121 | $3,299 | $19,427,694 |
| AIStrategy9LongandShort | ES | 0.86 | 7 | $629 | $2,570,304 | 47 | $3,107 | $17,245,581 |
| AIStrategy9LongandShort | NQ | 0.92 | 4 | $701 | $2,644,372 | 24 | $3,089 | $15,852,283 |
| Strategy40 | NQ | 0.95 | 8 | $658 | $2,426,144 | 51 | $3,006 | $15,038,354 |
| Strategy77c_B_Enhanced | ES | 0.56 | 104 | $2,125 | $13,457,432 | 150+ | $2,985 | $19,387,623 |
| Strategy66a | ES | 0.86 | 12 | $553 | $2,264,674 | 87 | $2,962 | $16,374,604 |
| Strategy43 | NQ | 1.15 | 4 | $716 | $2,163,855 | 22 | $2,903 | $11,910,240 |
| Strategy66a | NQ | 0.92 | 7 | $583 | $2,234,926 | 43 | $2,656 | $13,721,036 |
| AutoStrategy55 | ES | 0.64 | 12 | $501 | $2,765,224 | 86 | $2,652 | $19,753,750 |
| Strategy77c_B_Enhanced | NQ | 0.52 | 14 | $478 | $3,231,209 | 101 | $2,552 | $23,225,451 |
| Strategy45 | ES | 1.09 | 14 | $457 | $1,473,019 | 105 | $2,520 | $10,986,795 |
| Strategy41a | NQ | 0.66 | 8 | $507 | $2,700,302 | 52 | $2,449 | $17,632,578 |
| Strategy9_Enhanced | NQ | 1.24 | 4 | $594 | $1,670,671 | 21 | $2,318 | $8,799,791 |
| AutoStrategy | ES | 0.74 | 8 | $475 | $2,255,140 | 51 | $2,241 | $14,378,487 |
| Strategy91 | ES | 0.41 | 7 | $387 | $3,292,863 | 49 | $1,998 | $23,085,255 |
| Strategy40 | ES | 0.77 | 9 | $401 | $1,835,164 | 58 | $1,862 | $11,508,960 |
| Strategy46c | ES | 0.99 | 102 | $1,229 | $4,364,945 | 150+ | $1,751 | $6,391,081 |
| Strategy46c | NQ | 0.87 | 23 | $342 | $1,387,673 | 150+ | $1,691 | $8,883,400 |
| AutoStrategy55 | NQ | 0.53 | 6 | $380 | $2,514,521 | 34 | $1,604 | $14,225,146 |
| AutoStrategy93 | ES | 1.01 | 7 | $372 | $1,291,359 | 39 | $1,515 | $7,126,862 |
| Strategy66b | NQ | 0.79 | 8 | $331 | $1,467,949 | 49 | $1,497 | $8,942,086 |
| Strategy95 | ES | 0.55 | 10 | $289 | $1,867,987 | 69 | $1,475 | $12,860,586 |
| Strategy61a | ES | 0.85 | 76 | $795 | $3,290,402 | 150+ | $1,475 | $6,445,841 |
| AutoStrategy | NQ | 0.69 | 4 | $388 | $1,961,918 | 20 | $1,430 | $9,806,227 |
| Strategy2 | NQ | 0.92 | 4 | $393 | $1,507,348 | 19 | $1,387 | $7,169,983 |
| Strategy26 | NQ | 0.78 | 4 | $368 | $1,666,993 | 19 | $1,303 | $7,926,184 |
| Strategy24 | ES | 0.76 | 5 | $266 | $1,223,048 | 33 | $1,281 | $8,076,016 |
| Strategy24 | NQ | 0.70 | 3 | $311 | $1,527,956 | 17 | $1,276 | $8,663,503 |
| Strategy42 | ES | 0.84 | 5 | $253 | $1,040,859 | 34 | $1,262 | $7,100,444 |
| Strategy39 | ES | 0.52 | 7 | $247 | $1,668,995 | 47 | $1,224 | $11,214,779 |
| AutoStrategy93 | NQ | 1.10 | 3 | $347 | $1,085,330 | 14 | $1,200 | $5,066,534 |
| Strategy51 | ES | 0.79 | 9 | $241 | $1,072,260 | 60 | $1,185 | $7,114,999 |
| Strategy30 | NQ | 0.70 | 4 | $299 | $1,497,485 | 21 | $1,161 | $7,853,334 |
| Strategy32 | NQ | 0.81 | 4 | $286 | $1,222,709 | 22 | $1,157 | $6,715,927 |
| Strategy14 | NQ | 0.88 | 2 | $356 | $1,382,800 | 9 | $1,154 | $6,250,284 |
| Strategy50c1 | NQ | 0.69 | 6 | $247 | $1,262,505 | 38 | $1,145 | $7,939,714 |
| Strategy3_B_Enhanced | NQ | 0.96 | 2 | $430 | $1,534,652 | 7 | $1,140 | $5,376,920 |
| Strategy732023to2024v3 | ES | 0.32 | 2 | $572 | $6,217,551 | 5 | $1,132 | $15,610,244 |
| Strategy1 | NQ | 0.92 | 2 | $310 | $1,144,610 | 10 | $1,125 | $5,750,960 |
| Strategy26 | ES | 0.67 | 5 | $227 | $1,182,465 | 33 | $1,095 | $7,818,710 |
| AutoStrategy92 | NQ | 0.60 | 1 | $388 | $2,056,515 | 4 | $1,072 | $8,230,686 |
| Strategy42_A_Enhanced | ES | 0.81 | 10 | $203 | $885,431 | 71 | $1,071 | $6,301,244 |
| Strategy46 | ES | 0.60 | 6 | $216 | $1,266,988 | 40 | $1,057 | $8,438,823 |
| AutoStrategy98 | NQ | 0.94 | 4 | $230 | $848,067 | 25 | $1,046 | $5,288,703 |
| Strategy51 | NQ | 0.70 | 5 | $238 | $1,185,550 | 29 | $1,014 | $6,851,476 |
| Strategy44_Enhanced | NQ | 0.98 | 4 | $225 | $797,176 | 24 | $989 | $4,780,998 |
| AutoStrategy33 | ES | 0.61 | 5 | $216 | $1,236,666 | 31 | $979 | $7,663,878 |
| Strategy39_Enhanced | NQ | 0.45 | 5 | $234 | $1,817,792 | 28 | $967 | $10,126,051 |
| Strategy732019to2020 | NQ | 0.88 | 6 | $218 | $873,616 | 35 | $939 | $5,083,232 |
| Strategy5 | ES | 0.69 | 7 | $180 | $911,231 | 49 | $923 | $6,379,342 |
| Strategy50c1 | ES | 0.56 | 9 | $175 | $1,100,958 | 62 | $887 | $7,556,658 |
| AutoStrategy97 | ES | 0.41 | 1 | $298 | $2,296,734 | 4 | $863 | $9,184,095 |
| Strategy11 | NQ | 0.81 | 2 | $329 | $1,407,775 | 7 | $849 | $4,945,727 |
| Strategy61a | NQ | 0.50 | 16 | $155 | $1,095,165 | 118 | $837 | $7,972,898 |
| AutoStrategy81 | NQ | 0.57 | 1 | $238 | $1,322,119 | 5 | $828 | $6,612,202 |
| Strategy46 | NQ | 0.61 | 4 | $228 | $1,310,445 | 19 | $806 | $6,221,257 |
| keyed 1 Enhanced | NQ | 0.67 | 4 | $221 | $1,166,214 | 19 | $779 | $5,538,129 |
| AutoStrategy97 | NQ | 0.36 | 1 | $478 | $4,206,020 | 2 | $758 | $8,410,271 |
| Strategy60 | NQ | 1.12 | 2 | $383 | $1,200,515 | 5 | $749 | $3,007,311 |
| Strategy49 | NQ | 0.83 | 3 | $199 | $832,716 | 14 | $682 | $3,884,372 |
| Strategy41a | ES | 0.37 | 6 | $138 | $1,312,213 | 40 | $679 | $8,765,981 |
| keyed 115 | NQ | 1.10 | 2 | $291 | $925,497 | 6 | $661 | $2,786,190 |
| AutoStrategy78 | NQ | 0.77 | 2 | $217 | $965,844 | 8 | $650 | $3,874,671 |
| Strategy6 | NQ | 0.71 | 1 | $187 | $837,786 | 5 | $646 | $4,195,298 |
| Strategy5 | NQ | 0.67 | 4 | $160 | $832,151 | 21 | $622 | $4,377,927 |
| keyed 120a (June) | NQ | 0.68 | 2 | $241 | $1,221,427 | 7 | $619 | $4,281,367 |
| Strategy732023to2024v3 | NQ | 0.20 | 1 | $402 | $6,466,521 | 2 | $618 | $12,970,644 |
| Strategy3_D_Enhanced | NQ | 0.90 | 1 | $214 | $750,922 | 4 | $607 | $3,019,338 |
| Strategy29 | NQ | 0.65 | 2 | $236 | $1,259,602 | 7 | $604 | $4,415,905 |
| AutoStrategy78 | ES | 0.70 | 3 | $200 | $998,182 | 12 | $598 | $4,004,150 |
| Strategy13 | NQ | 0.72 | 1 | $170 | $749,326 | 5 | $598 | $3,766,309 |
| AutoStrategy33 | NQ | 0.48 | 3 | $197 | $1,428,030 | 12 | $595 | $5,712,565 |
| AutoStrategy101 | NQ | 0.75 | 2 | $195 | $885,042 | 8 | $583 | $3,548,506 |
| Strategy46e | ES | 0.48 | 5 | $141 | $1,029,588 | 27 | $565 | $5,551,908 |
| keyed 120a (June) | ES | 0.65 | 3 | $187 | $1,013,997 | 12 | $562 | $4,058,829 |
| Strategy83b | ES | 0.42 | 9 | $112 | $937,750 | 61 | $561 | $6,348,744 |
| AutoStrategy88 | NQ | 0.58 | 2 | $249 | $1,498,913 | 6 | $559 | $4,496,950 |
| Strategy1_Enhanced | NQ | 0.66 | 2 | $155 | $795,773 | 10 | $554 | $3,973,636 |
| Strategy57 | NQ | 0.98 | 3 | $151 | $531,204 | 15 | $548 | $2,639,403 |
| Strategy49_A_Enhanced | NQ | 0.75 | 5 | $123 | $574,165 | 30 | $545 | $3,440,215 |
| Strategy50i | NQ | 0.62 | 5 | $121 | $681,133 | 31 | $545 | $4,184,782 |
| Strategy84filter | NQ | 0.87 | 2 | $163 | $633,197 | 9 | $536 | $2,853,444 |
| CHAuthorityVWAP_Simple_Fixed | NQ | 0.98 | 3 | $166 | $589,265 | 13 | $536 | $2,541,309 |
| Strategy81Long | ES | 0.77 | 4 | $157 | $722,726 | 18 | $526 | $3,221,926 |
| Strategy9_Enhanced | ES | 0.63 | 3 | $132 | $717,596 | 16 | $515 | $3,837,931 |
| Strategy732019to2020 | ES | 0.67 | 6 | $106 | $557,296 | 38 | $497 | $3,533,094 |
| Strategy50a1 | NQ | 0.54 | 3 | $143 | $926,773 | 14 | $495 | $4,316,324 |
| Strategy28 | NQ | 0.58 | 2 | $186 | $1,107,352 | 7 | $478 | $3,879,217 |
| AutoStrategy98 | ES | 0.67 | 5 | $107 | $551,850 | 30 | $470 | $3,312,623 |
| Strategy50 | NQ | 0.53 | 3 | $154 | $1,014,265 | 12 | $464 | $4,052,292 |
| keyed 210A | NQ | 0.74 | 2 | $175 | $819,059 | 7 | $449 | $2,873,073 |
| Strategy3_B_Enhanced | ES | 0.64 | 2 | $153 | $825,749 | 8 | $447 | $3,306,484 |
| Strategy30 | ES | 0.49 | 4 | $112 | $792,802 | 21 | $433 | $4,161,951 |
| Strategy31 | NQ | 0.99 | 1 | $188 | $604,293 | 3 | $423 | $1,816,828 |
| Strategy46e | NQ | 0.47 | 3 | $130 | $952,477 | 13 | $420 | $4,125,364 |
| Strategy50a1 | ES | 0.49 | 4 | $91 | $649,532 | 25 | $416 | $4,054,114 |
| Strategy52aRevised | NQ | 0.77 | 3 | $127 | $574,391 | 13 | $410 | $2,484,800 |
| keyed 210B | NQ | 0.68 | 1 | $112 | $526,711 | 5 | $385 | $2,641,895 |
| Strategy39 | NQ | 0.35 | 3 | $110 | $1,103,895 | 14 | $376 | $5,142,040 |
| AutoStrategy94 | ES | 0.34 | 1 | $183 | $1,703,844 | 3 | $373 | $5,113,102 |
| AutoStrategy81 | ES | 0.39 | 2 | $188 | $1,687,498 | 5 | $372 | $4,219,459 |
| AutoStrategy76 | ES | 0.55 | 2 | $101 | $625,919 | 10 | $365 | $3,138,351 |
| Claude37 | NQ | 0.45 | 4 | $107 | $829,176 | 18 | $362 | $3,747,187 |
| AutoStrategy90 | NQ | 0.43 | 1 | $226 | $1,672,014 | 2 | $343 | $3,342,959 |
| Strategy56 | ES | 0.73 | 3 | $109 | $522,039 | 12 | $328 | $2,089,774 |
| Strategy66b | ES | 0.36 | 6 | $73 | $700,322 | 36 | $322 | $4,197,833 |
| AutoStrategy79 | NQ | 0.55 | 3 | $113 | $721,413 | 11 | $313 | $2,645,222 |
| Strategy6 | ES | 0.55 | 2 | $138 | $869,541 | 6 | $313 | $2,610,926 |
| Strategy87 | NQ | 0.82 | 5 | $71 | $304,289 | 30 | $305 | $1,773,641 |
| Strategy60 | ES | 0.70 | 2 | $134 | $666,390 | 6 | $303 | $2,002,237 |
| Strategy72Equities | NQ | 0.63 | 4 | $71 | $389,207 | 23 | $294 | $2,194,754 |
| Strategy62 | NQ | 0.53 | 2 | $99 | $646,531 | 8 | $288 | $2,599,027 |
| keyed 115 | ES | 0.80 | 2 | $110 | $474,987 | 7 | $285 | $1,667,110 |
| Strategy69 | NQ | 1.04 | 2 | $84 | $274,952 | 9 | $278 | $1,243,909 |
| Strategy7202122 | ES | 0.58 | 2 | $123 | $743,390 | 6 | $278 | $2,231,206 |
| Strategy6_B_Enhanced | NQ | 0.71 | 1 | $95 | $422,200 | 4 | $270 | $1,688,554 |
| AutoStrategy90 | ES | 0.29 | 1 | $130 | $1,438,998 | 3 | $270 | $4,317,611 |
| Strategy3 | NQ | 0.65 | 1 | $179 | $875,329 | 2 | $267 | $1,754,959 |
| Strategy61d | NQ | 0.47 | 3 | $67 | $497,713 | 16 | $264 | $2,658,286 |
| Strategy63c | ES | 0.67 | 7 | $60 | $315,964 | 40 | $257 | $1,813,585 |
| Strategy42_A_Enhanced | NQ | 0.52 | 3 | $79 | $534,288 | 13 | $255 | $2,318,114 |
| Strategy47 | ES | 0.97 | 4 | $59 | $211,584 | 24 | $253 | $1,240,702 |
| Strategy94v3 | NQ | 0.68 | 1 | $85 | $395,527 | 4 | $243 | $1,594,580 |
| Strategy15c_Enhanced | NQ | 0.35 | 3 | $86 | $866,617 | 11 | $241 | $3,176,685 |
| Strategy50 | ES | 0.42 | 3 | $63 | $522,984 | 15 | $235 | $2,613,704 |
| Strategy94v3 | ES | 0.71 | 2 | $87 | $421,240 | 7 | $232 | $1,480,990 |
| Strategy82 | NQ | 0.59 | 2 | $58 | $330,402 | 11 | $229 | $1,813,823 |
| AutoStrategy88 | ES | 0.45 | 2 | $98 | $766,304 | 6 | $218 | $2,298,058 |
| Strategy8 | NQ | 0.49 | 1 | $141 | $920,887 | 2 | $215 | $1,841,692 |
| Strategy50d | ES | 0.65 | 4 | $57 | $307,418 | 20 | $210 | $1,536,718 |
| Strategy3_C_Enhanced | NQ | 0.73 | 1 | $125 | $541,301 | 2 | $199 | $1,086,517 |
| keyed 134 | NQ | 0.59 | 2 | $76 | $442,660 | 7 | $194 | $1,550,161 |
| Strategy77c_A_Enhanced | NQ | 0.33 | 2 | $51 | $529,451 | 10 | $185 | $2,648,335 |
| Strategy3_C_Enhanced | ES | 0.70 | 1 | $65 | $297,033 | 4 | $184 | $1,193,231 |
| Strategy43 | ES | 0.37 | 2 | $63 | $585,639 | 8 | $184 | $2,345,124 |
| Manus | ES | 0.64 | 2 | $45 | $237,134 | 11 | $180 | $1,308,828 |
| keyed 3 Enhanced (July) | NQ | 0.59 | 1 | $117 | $626,303 | 2 | $179 | $1,257,341 |
| keyed 120a Enhanced (July) | NQ | 0.37 | 1 | $63 | $551,454 | 4 | $170 | $2,208,784 |
| Strategy56 | NQ | 0.55 | 1 | $49 | $287,706 | 5 | $167 | $1,440,055 |
| Strategy1_Enhanced | ES | 0.34 | 2 | $48 | $474,815 | 9 | $154 | $2,135,915 |
| Strategy28 | ES | 0.39 | 2 | $67 | $600,323 | 6 | $153 | $1,801,719 |
| keyed 2 Enhanced | NQ | 1.21 | 2 | $46 | $129,542 | 9 | $150 | $584,386 |
| Strategy9 | NQ | 0.49 | 1 | $92 | $595,729 | 2 | $149 | $1,193,346 |
| Strategy3_A_Enhanced | NQ | 0.56 | 1 | $68 | $384,899 | 3 | $145 | $1,157,127 |
| Strategy8 | ES | 0.43 | 1 | $68 | $507,378 | 3 | $144 | $1,522,053 |
| keyed 159 | NQ | 0.68 | 1 | $52 | $240,699 | 4 | $142 | $954,468 |
| Strategy50d | NQ | 0.53 | 2 | $46 | $299,466 | 8 | $137 | $1,198,135 |
| Strategy3_D_Enhanced | ES | 0.48 | 1 | $61 | $399,509 | 3 | $135 | $1,201,150 |
| Strategy3_A_Enhanced | ES | 0.54 | 2 | $68 | $441,592 | 5 | $134 | $1,105,247 |
| AIStrategy6ShortandLong | NQ | 0.62 | 1 | $90 | $461,619 | 2 | $133 | $920,427 |
| Strategy7202122 | NQ | 0.38 | 1 | $82 | $688,995 | 2 | $129 | $1,378,573 |
| Strategy13 | ES | 0.36 | 1 | $47 | $414,413 | 4 | $129 | $1,662,807 |
| AutoStrategy76 | NQ | 0.36 | 1 | $60 | $535,566 | 3 | $128 | $1,610,917 |
| keyed 5 Enhanced | ES | 0.53 | 2 | $50 | $321,092 | 7 | $128 | $1,124,209 |
| Strategy12 | NQ | 0.46 | 1 | $126 | $872,548 | 1 | $126 | $872,548 |
| Strategy9 | ES | 0.46 | 1 | $47 | $321,595 | 4 | $125 | $1,289,247 |
| Strategy23 | NQ | 0.40 | 2 | $32 | $273,210 | 10 | $118 | $1,365,611 |
| Strategy60a | NQ | 0.55 | 1 | $81 | $470,826 | 2 | $117 | $941,953 |
| Strategy29 | ES | 0.33 | 1 | $34 | $322,205 | 5 | $117 | $1,612,329 |
| Strategy64c | NQ | 0.58 | 2 | $44 | $261,893 | 7 | $115 | $915,033 |
| Strategy11 | ES | 0.35 | 1 | $40 | $365,407 | 4 | $112 | $1,464,444 |
| Strategy49 | ES | 0.41 | 2 | $34 | $286,942 | 9 | $111 | $1,293,936 |
| Strategy52aRevised | ES | 0.56 | 3 | $40 | $253,868 | 11 | $111 | $928,052 |
| AutoStrategy101 | ES | 0.36 | 2 | $50 | $485,722 | 5 | $98 | $1,214,994 |
| Strategy90 | NQ | 0.30 | 2 | $33 | $375,605 | 8 | $96 | $1,500,423 |
| AutoStrategy72 | NQ | 0.31 | 1 | $35 | $365,564 | 4 | $95 | $1,465,244 |
| Strategy63h | ES | 0.51 | 6 | $21 | $149,189 | 33 | $88 | $820,647 |
| Claude37 | ES | 0.23 | 3 | $22 | $340,232 | 16 | $88 | $1,823,329 |
| Strategy63c | NQ | 0.49 | 2 | $25 | $169,172 | 9 | $83 | $771,652 |
| Strategy59 | NQ | 0.25 | 2 | $39 | $539,298 | 5 | $76 | $1,349,349 |
| Strategy69a | ES | 0.54 | 2 | $29 | $182,758 | 7 | $75 | $639,118 |
| AutoStrategy79 | ES | 0.30 | 1 | $26 | $277,180 | 4 | $74 | $1,109,418 |
| keyed 120a Enhanced (July) | ES | 0.26 | 1 | $25 | $306,233 | 4 | $72 | $1,225,935 |
| Strategy77c_A_Enhanced | ES | 0.17 | 3 | $20 | $402,818 | 14 | $69 | $1,881,966 |
| Strategy53 | NQ | 0.67 | 1 | $25 | $118,068 | 4 | $68 | $476,944 |
| Strategy42 | NQ | 0.25 | 1 | $31 | $389,217 | 3 | $67 | $1,168,769 |
| AutoStrategy67 | NQ | 0.35 | 1 | $48 | $437,277 | 2 | $67 | $873,942 |
| Strategy84filter | ES | 0.37 | 1 | $19 | $168,228 | 5 | $66 | $841,639 |
| Strategy62a | ES | 0.59 | 3 | $17 | $100,192 | 16 | $66 | $531,778 |
| Strategy106_A_Enhanced | NQ | 0.36 | 1 | $66 | $587,206 | 1 | $66 | $587,206 |
| Strategy56c | NQ | 0.39 | 1 | $45 | $365,442 | 2 | $62 | $731,107 |
| Strategy90 | ES | 0.19 | 3 | $17 | $310,028 | 15 | $62 | $1,548,757 |
| Strategy45 | NQ | 0.23 | 2 | $31 | $485,244 | 5 | $61 | $1,213,239 |
| Manus | NQ | 0.45 | 1 | $27 | $188,465 | 3 | $61 | $566,682 |
| AutoStrategy92 | ES | 0.12 | 1 | $58 | $1,552,598 | 1 | $58 | $1,552,598 |
| Strategy72Equities | ES | 0.41 | 3 | $14 | $116,435 | 17 | $58 | $657,802 |
| CHAuthorityVWAP_Simple_Fixed | ES | 0.34 | 2 | $20 | $204,728 | 7 | $52 | $715,804 |
| Strategy57 | ES | 0.42 | 2 | $20 | $162,558 | 7 | $50 | $567,700 |
| Strategy50i | ES | 0.25 | 3 | $15 | $214,655 | 13 | $48 | $926,743 |
| AutoStrategy67 | ES | 0.35 | 1 | $27 | $242,883 | 2 | $43 | $486,424 |
| keyed 134 | ES | 0.33 | 2 | $20 | $208,285 | 6 | $43 | $624,926 |
| Strategy48a | NQ | 0.14 | 5 | $42 | $977,530 | 6 | $43 | $1,142,999 |
| Strategy48d | NQ | 0.14 | 5 | $42 | $977,530 | 6 | $43 | $1,142,999 |
| Strategy3 | ES | 0.26 | 1 | $38 | $470,187 | 1 | $38 | $470,187 |
| Strategy2v2 | NQ | 0.29 | 1 | $17 | $189,677 | 3 | $37 | $571,170 |
| Strategy81Long | NQ | 0.25 | 1 | $13 | $167,350 | 4 | $37 | $671,407 |
| Strategy32 | ES | 0.19 | 2 | $19 | $341,085 | 5 | $37 | $852,748 |
| Strategy253 | NQ | 0.14 | 2 | $9 | $221,779 | 11 | $36 | $1,218,965 |
| Strategy54_Enhanced | NQ | 0.47 | 2 | $17 | $123,992 | 5 | $33 | $310,361 |
| Strategy14 | ES | 0.18 | 1 | $21 | $373,970 | 2 | $33 | $748,586 |
| Strategy64c | ES | 0.34 | 2 | $13 | $138,185 | 6 | $31 | $413,835 |
| Strategy79 | NQ | 0.10 | 1 | $28 | $919,322 | 1 | $28 | $919,322 |
| Strategy49_A_Enhanced | ES | 0.21 | 2 | $8 | $121,282 | 10 | $28 | $606,788 |
| Strategy62a | NQ | 0.33 | 1 | $8 | $77,574 | 5 | $27 | $388,843 |
| Strategy0_A_Enhanced | NQ | 0.48 | 1 | $7 | $43,326 | 6 | $27 | $265,443 |
| Strategy63e | NQ | 0.67 | 1 | $7 | $34,908 | 5 | $27 | $174,850 |
| Strategy69a | NQ | 0.33 | 1 | $16 | $153,272 | 2 | $24 | $306,372 |
| Strategy6_B_Enhanced | ES | 0.26 | 1 | $16 | $188,384 | 2 | $24 | $376,914 |
| AutoStrategy63 | NQ | 0.15 | 1 | $10 | $218,835 | 3 | $23 | $656,642 |
| Strategy10 | NQ | 0.15 | 1 | $23 | $467,732 | 1 | $23 | $467,732 |
| Strategy60a | ES | 0.26 | 1 | $21 | $257,000 | 1 | $21 | $257,000 |
| Strategy54_Enhanced | ES | 0.39 | 2 | $7 | $64,891 | 7 | $20 | $227,041 |
| Strategy14_A_Enhanced | NQ | 0.49 | 1 | $13 | $81,400 | 2 | $20 | $162,575 |
| Strategy41 | ES | 0.40 | 1 | $7 | $54,854 | 4 | $20 | $220,508 |
| Strategy14_B_Enhanced | NQ | 0.31 | 1 | $12 | $122,443 | 2 | $19 | $244,733 |
| Strategy47_C_Enhanced | ES | 0.44 | 1 | $6 | $42,431 | 4 | $17 | $169,116 |
| Strategy63g | NQ | 0.31 | 1 | $5 | $46,899 | 5 | $15 | $234,448 |
| keyed 1 Enhanced | ES | 0.12 | 1 | $6 | $168,124 | 3 | $14 | $504,379 |
| Strategy2 | ES | 0.11 | 1 | $8 | $230,373 | 2 | $13 | $460,799 |
| Strategy63g | ES | 0.33 | 2 | $4 | $44,939 | 8 | $13 | $180,033 |
| Strategy87 | ES | 0.24 | 2 | $5 | $71,470 | 7 | $13 | $249,669 |
| Strategy6_A_Enhanced | NQ | 0.25 | 1 | $12 | $161,406 | 1 | $12 | $161,406 |
| AIStrategy6ShortandLong | ES | 0.13 | 1 | $12 | $280,681 | 1 | $12 | $280,681 |
| Strategy106_A_Enhanced | ES | 0.11 | 1 | $10 | $304,850 | 1 | $10 | $304,850 |
| Strategy42_B_Enhanced | NQ | 0.40 | 1 | $6 | $51,950 | 2 | $10 | $103,682 |
| Strategy106_B_Enhanced | NQ | 0.09 | 1 | $10 | $345,930 | 1 | $10 | $345,930 |
| Strategy63a | NQ | 0.19 | 1 | $4 | $69,200 | 3 | $9 | $209,572 |
| Strategy82 | ES | 0.16 | 1 | $4 | $72,870 | 3 | $8 | $218,744 |
| Strategy50g1 | ES | 0.15 | 1 | $3 | $70,860 | 3 | $7 | $212,753 |
| Strategy63h | NQ | 0.86 | 1 | $3 | $10,144 | 4 | $7 | $39,537 |
| Strategy14_B_Enhanced | ES | 0.19 | 1 | $4 | $72,972 | 2 | $7 | $145,891 |
| Strategy100 | NQ | 0.12 | 1 | $7 | $169,485 | 1 | $7 | $169,485 |
| Strategy44_Enhanced | ES | 0.13 | 1 | $4 | $96,083 | 2 | $6 | $192,234 |
| Strategy50g1 | NQ | 0.10 | 1 | $4 | $137,182 | 2 | $6 | $274,538 |
| Strategy14_A_Enhanced | ES | 0.27 | 1 | $4 | $47,337 | 2 | $6 | $94,698 |
| Strategy78scalper2 | NQ | 0.57 | 1 | $6 | $31,942 | 1 | $6 | $31,942 |
| Strategy41 | NQ | 0.18 | 1 | $6 | $99,340 | 1 | $6 | $99,340 |
| CHAuthorityVWAP_Touch | NQ | 0.38 | 1 | $5 | $44,031 | 1 | $5 | $44,031 |
| Strategy2v2 | ES | 0.11 | 1 | $4 | $99,275 | 2 | $5 | $198,816 |
| Strategy63e | ES | 0.30 | 1 | $2 | $18,284 | 4 | $5 | $72,898 |
| keyed 2 Enhanced | ES | 0.25 | 1 | $3 | $34,343 | 2 | $4 | $68,765 |
| Strategy47_C_Enhanced | NQ | 0.15 | 1 | $4 | $89,692 | 1 | $4 | $89,692 |
| Strategy69v2 | ES | 0.47 | 1 | $2 | $13,804 | 3 | $4 | $41,529 |
| Strategy31 | ES | 0.04 | 1 | $4 | $323,206 | 1 | $4 | $323,206 |
| AutoStrategy72 | ES | 0.06 | 1 | $4 | $216,944 | 1 | $4 | $216,944 |
| AutoStrategy99_Enhanced | NQ | 0.30 | 1 | $3 | $27,400 | 2 | $4 | $55,043 |
| Strategy47 | NQ | 0.09 | 1 | $3 | $112,834 | 1 | $3 | $112,834 |
| keyed 131 | NQ | 0.11 | 1 | $3 | $97,384 | 1 | $3 | $97,384 |
| Strategy63a | ES | 0.24 | 1 | $2 | $21,048 | 3 | $3 | $63,282 |
| Strategy108v2_A_Enhanced | NQ | 0.15 | 1 | $3 | $68,440 | 1 | $3 | $68,440 |
| Strategy48 | NQ | 0.10 | 1 | $3 | $95,751 | 1 | $3 | $95,751 |
| Strategy5_A_Enhanced | NQ | 0.13 | 1 | $3 | $67,836 | 1 | $3 | $67,836 |
| Strategy78c1unlocked | NQ | 0.20 | 1 | $3 | $41,367 | 1 | $3 | $41,367 |
| Strategy732023to2024 | NQ | 0.04 | 1 | $3 | $222,346 | 1 | $3 | $222,346 |
| Strategy63f | NQ | 0.23 | 1 | $2 | $34,462 | 1 | $2 | $34,462 |
| Strategy63d | NQ | 0.29 | 1 | $2 | $18,714 | 2 | $2 | $37,420 |
| Strategy0_A_Enhanced | ES | 0.17 | 1 | $1 | $20,982 | 2 | $2 | $42,055 |
| keyed 3 Enhanced (July) | ES | 0.01 | 1 | $2 | $337,699 | 1 | $2 | $337,699 |
| Strategy42_B_Enhanced | ES | 0.19 | 1 | $2 | $25,343 | 1 | $2 | $25,343 |
| Strategy69 | ES | 0.07 | 1 | $1 | $68,848 | 1 | $1 | $68,848 |
| Strategy94 | NQ | 0.09 | 1 | $1 | $40,414 | 1 | $1 | $40,414 |
| Strategy53 | ES | 0.05 | 1 | $1 | $64,383 | 1 | $1 | $64,383 |
| Strategy67min17 | NQ | 0.19 | 1 | $1 | $18,364 | 1 | $1 | $18,364 |
| Strategy67min16 | NQ | 0.19 | 1 | $1 | $18,358 | 1 | $1 | $18,358 |
| Strategy67min15 | NQ | 0.19 | 1 | $1 | $18,359 | 1 | $1 | $18,359 |
| Strategy63d | ES | 0.22 | 1 | $1 | $10,442 | 2 | $1 | $20,845 |
| Strategy0 | ES | 0.16 | 1 | $0 | $6,339 | 4 | $1 | $25,328 |
| Strategy63f | ES | 0.13 | 1 | $1 | $18,166 | 1 | $1 | $18,166 |
| AutoStrategy99_Enhanced | ES | 0.16 | 1 | $0 | $9,023 | 2 | $1 | $18,058 |
| Strategy67min14 | NQ | 0.05 | 1 | $1 | $32,083 | 1 | $1 | $32,083 |
| Strategy67min12 | NQ | 0.04 | 1 | $0 | $36,134 | 1 | $0 | $36,134 |
| Strategy50c1rev | NQ | 0.01 | 1 | $0 | $110,652 | 1 | $0 | $110,652 |
| Strategy50c1rev | ES | 0.01 | 1 | $0 | $58,917 | 1 | $0 | $58,917 |
| Strategy253 | ES | 0.01 | 1 | $0 | $44,720 | 1 | $0 | $44,720 |

## MNQ and MES

| Size rule | Class-markets | Sum of the single capitals | Book: net a day | Sharpe | Before 2024: net a day (Sharpe) | Since 2024: net a day (Sharpe) | Book: capital at 0.5% a day | Largest drawdown | Mean (largest) correlation of days | Most contracts at one moment, long plus short |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 90% of the Sharpe ratio kept | 260 | $136,197,889 | $21,450 | 0.72 | $11,908 (0.54) | $36,924 (0.95) | $94,196,662 | $12,964,700 | 0.05 (0.93) | MNQ 1121 (net 1105), MES 1114 (net 1100) |
| two thirds kept | 260 | $268,776,810 | $39,826 | 0.96 | $15,627 (0.56) | $79,072 (1.39) | $131,323,818 | $14,068,310 | 0.05 (0.93) | MNQ 2670 (net 2588), MES 2079 (net 2021) |
| within the participation limit, each class-market at the smaller of its limit size and its most profitable size | 33 | $800,982 | $89 | 0.94 | −$3 (-0.05) | $239 (1.89) | $299,322 | $33,449 | 0.05 (0.58) | MNQ 5 (net 5), MES 23 (net 23) |
| two thirds kept, cut to the participation limit | 33 | $733,925 | $87 | 1.02 | $4 (0.06) | $222 (1.92) | $271,857 | $27,126 | 0.05 (0.58) | MNQ 5 (net 5), MES 21 (net 20) |
| within the participation limit, the best tested candidate of each class and market for that size | 54 | $1,189,834 | $134 | 1.18 | $5 (0.06) | $344 (2.25) | $362,286 | $37,285 | 0.03 (0.81) | MNQ 10 (net 9), MES 29 (net 27) |

The last row takes, for every class and market, the candidate of the final comparison that nets most a day at the smaller of the limit's size and its most profitable size (named on the class's page with its settings): keyed 115 MNQ `s2c` (delivered: `s1c`) 1 contract, $25 a day; Strategy3_C_Enhanced MES `s1b` 3 contracts, $19 a day; Strategy42_A_Enhanced MES `s1h` (delivered: `s2`) 6 contracts, $14 a day; keyed 115 MES `s1c` 5 contracts, $13 a day; Strategy3_A_Enhanced MES `s1h` 3 contracts, $12 a day; keyed 159 MNQ `s2c` 2 contracts, $9 a day; Strategy3_D_Enhanced MES `s1h` 1 contract, $9 a day; Strategy40 MES `s2` 1 contract, $6 a day; Strategy15c_Enhanced MES `s1h` (delivered: `s2`) 2 contracts, $5 a day; Strategy1_Enhanced MES `s1b` (delivered: `s1`) 1 contract, $5 a day; AutoStrategy67 MNQ `reference` (delivered: `s1b`) 1 contract, $5 a day; Strategy9_Enhanced MES `s1b` 1 contract, $4 a day; keyed 134 MNQ `s1c` 1 contract, $4 a day; Strategy42_A_Enhanced MNQ `reference` (delivered: `s2`) 1 contract, $4 a day; and 40 smaller ones.

The micro contracts start later than the minis: the table counts a day before a market's first data, and a day its data lack, as no result. On the days both micro markets have data (from 2021-12-01):

| Size rule | Days | Net a day | Sharpe | Capital at 0.5% a day |
|---|---:|---:|---:|---:|
| 90% of the Sharpe ratio kept | 1,274 | $23,326 | 0.67 | $111,244,553 |
| two thirds kept | 1,274 | $50,603 | 1.02 | $156,810,574 |

| Strategy | Market | Sharpe at one contract | Size (90%) | Net a day | Capital | Size (two thirds) | Net a day | Capital |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy25 | MNQ | 0.60 | 150+ | $10,831 | $63,002,205 | 150+ | $10,831 | $63,002,205 |
| Strategy25 | MES | 0.61 | 150+ | $6,231 | $35,755,708 | 150+ | $6,231 | $35,755,708 |
| AutoStrategy83 | MNQ | 0.92 | 33 | $995 | $3,814,023 | 150+ | $3,800 | $17,203,721 |
| AutoStrategy83 | MES | 0.74 | 24 | $482 | $2,298,946 | 150+ | $2,356 | $14,223,884 |
| Strategy39_Enhanced | MES | 1.22 | 30 | $284 | $821,249 | 150+ | $1,173 | $4,075,468 |
| Strategy61b | MNQ | 1.11 | 16 | $191 | $602,842 | 120 | $1,057 | $4,508,534 |
| Strategy95 | MNQ | 0.96 | 19 | $178 | $654,083 | 150+ | $1,038 | $5,144,211 |
| AutoStrategy77 | MNQ | 1.02 | 15 | $164 | $563,418 | 118 | $948 | $4,415,462 |
| Strategy40rev | MNQ | 0.70 | 11 | $173 | $871,552 | 80 | $932 | $6,342,144 |
| Strategy61b | MES | 1.31 | 20 | $160 | $430,525 | 150+ | $898 | $3,205,323 |
| AutoStrategy77 | MES | 1.39 | 16 | $143 | $360,107 | 124 | $814 | $2,777,352 |
| Strategy91 | MNQ | 0.40 | 11 | $119 | $1,043,443 | 81 | $647 | $7,694,106 |
| Strategy83b | MNQ | 1.09 | 19 | $112 | $360,591 | 149 | $645 | $2,811,867 |
| Strategy96NQ | MNQ | 0.59 | 150+ | $606 | $3,373,855 | 150+ | $606 | $3,373,855 |
| Strategy40 | MNQ | 0.95 | 14 | $119 | $444,128 | 95 | $583 | $2,924,883 |
| Strategy39 | MES | 1.00 | 14 | $105 | $371,851 | 102 | $564 | $2,686,834 |
| Strategy77c_B_Enhanced | MES | 0.82 | 150+ | $532 | $2,251,383 | 150+ | $532 | $2,251,383 |
| AIStrategy9LongandShort | MNQ | 0.94 | 6 | $109 | $406,293 | 37 | $496 | $2,503,105 |
| Strategy41a | MNQ | 0.65 | 13 | $80 | $433,333 | 95 | $435 | $3,180,144 |
| Strategy95 | MES | 0.83 | 12 | $71 | $298,758 | 92 | $399 | $2,282,708 |
| Strategy40rev | MES | 0.76 | 7 | $71 | $325,169 | 47 | $351 | $2,183,899 |
| Strategy77c_B_Enhanced | MNQ | 0.53 | 16 | $56 | $377,067 | 121 | $316 | $2,843,910 |
| Strategy43 | MNQ | 1.09 | 4 | $69 | $218,440 | 25 | $313 | $1,367,310 |
| Strategy9_Enhanced | MNQ | 1.23 | 4 | $61 | $171,003 | 25 | $279 | $1,071,679 |
| Strategy50c1 | MES | 0.83 | 14 | $48 | $203,422 | 104 | $261 | $1,493,812 |
| Strategy26 | MNQ | 0.90 | 5 | $55 | $213,060 | 32 | $260 | $1,366,028 |
| AutoStrategy93 | MNQ | 1.17 | 4 | $49 | $146,287 | 25 | $229 | $922,158 |
| Strategy83b | MES | 0.81 | 14 | $37 | $162,242 | 107 | $210 | $1,229,441 |
| Strategy61a | MNQ | 0.57 | 38 | $62 | $379,476 | 150+ | $208 | $1,482,049 |
| Strategy26 | MES | 0.98 | 6 | $44 | $156,795 | 35 | $189 | $915,005 |
| Strategy39_Enhanced | MNQ | 0.45 | 8 | $38 | $297,211 | 53 | $187 | $1,961,747 |
| AutoStrategy55 | MNQ | 0.51 | 6 | $37 | $256,877 | 41 | $187 | $1,753,153 |
| Strategy66a | MNQ | 0.76 | 6 | $43 | $199,493 | 35 | $186 | $1,165,811 |
| Strategy66b | MNQ | 0.78 | 8 | $34 | $149,975 | 55 | $169 | $1,026,961 |
| Strategy24 | MES | 0.99 | 5 | $38 | $134,312 | 30 | $169 | $806,184 |
| Strategy15c_Enhanced | MES | 0.70 | 9 | $34 | $172,223 | 60 | $168 | $1,143,334 |
| AutoStrategy98 | MNQ | 1.03 | 6 | $37 | $125,744 | 36 | $165 | $753,364 |
| Strategy3_B_Enhanced | MNQ | 0.97 | 2 | $45 | $156,681 | 10 | $160 | $784,426 |
| Strategy66a | MES | 0.78 | 7 | $34 | $152,919 | 44 | $157 | $959,341 |
| Strategy40 | MES | 0.86 | 7 | $38 | $155,212 | 39 | $151 | $831,755 |
| AutoStrategy | MNQ | 0.64 | 4 | $37 | $201,981 | 22 | $149 | $1,111,431 |
| AIStrategy9LongandShort | MES | 0.80 | 4 | $38 | $167,421 | 21 | $149 | $878,905 |
| AutoStrategy | MES | 0.72 | 5 | $33 | $161,686 | 30 | $148 | $969,933 |
| Strategy32 | MNQ | 0.65 | 5 | $36 | $191,994 | 28 | $148 | $1,073,220 |
| Strategy46c | MNQ | 0.91 | 19 | $28 | $110,623 | 133 | $145 | $760,827 |
| Strategy50c1 | MNQ | 0.67 | 7 | $29 | $150,548 | 48 | $145 | $1,028,403 |
| Strategy1 | MNQ | 0.89 | 3 | $46 | $181,292 | 12 | $139 | $727,927 |
| Strategy51 | MNQ | 0.69 | 6 | $29 | $145,331 | 38 | $134 | $918,414 |
| Claude37 | MES | 0.69 | 10 | $25 | $129,339 | 66 | $125 | $854,387 |
| Strategy14 | MNQ | 0.82 | 2 | $34 | $140,031 | 10 | $123 | $702,826 |
| AutoStrategy55 | MES | 0.49 | 7 | $26 | $182,522 | 45 | $122 | $1,170,651 |
| AutoStrategy93 | MES | 1.05 | 5 | $29 | $97,421 | 28 | $121 | $544,113 |
| Strategy2 | MNQ | 0.77 | 3 | $26 | $116,658 | 18 | $114 | $701,654 |
| Strategy5 | MNQ | 0.74 | 5 | $23 | $109,901 | 33 | $114 | $725,951 |
| AutoStrategy92 | MNQ | 0.44 | 1 | $42 | $300,517 | 4 | $112 | $1,202,544 |
| Strategy11 | MNQ | 0.82 | 2 | $34 | $142,421 | 9 | $111 | $643,368 |
| Strategy45 | MES | 0.99 | 8 | $23 | $82,875 | 51 | $109 | $526,214 |
| AutoStrategy101 | MNQ | 0.80 | 3 | $31 | $135,080 | 14 | $106 | $631,616 |
| AutoStrategy33 | MES | 0.73 | 5 | $27 | $131,303 | 26 | $106 | $682,206 |
| Strategy60 | MNQ | 1.11 | 2 | $40 | $122,829 | 7 | $102 | $431,026 |
| Strategy61a | MES | 0.53 | 21 | $16 | $106,891 | 150+ | $86 | $753,087 |
| Strategy72Equities | MNQ | 0.63 | 10 | $18 | $99,350 | 65 | $84 | $633,301 |
| Strategy732019to2020 | MNQ | 0.87 | 5 | $18 | $74,227 | 30 | $82 | $447,202 |
| Strategy6 | MNQ | 0.70 | 2 | $35 | $171,056 | 6 | $79 | $513,682 |
| Strategy46 | MNQ | 0.61 | 3 | $18 | $99,287 | 18 | $77 | $595,398 |
| Strategy49_A_Enhanced | MNQ | 0.77 | 6 | $15 | $70,665 | 39 | $74 | $460,761 |
| Strategy50 | MNQ | 0.56 | 3 | $17 | $103,744 | 18 | $74 | $621,803 |
| Strategy42 | MES | 0.81 | 3 | $17 | $70,879 | 18 | $73 | $427,305 |
| Strategy50a1 | MNQ | 0.54 | 4 | $19 | $126,389 | 20 | $72 | $630,846 |
| keyed 115 | MNQ | 1.00 | 2 | $27 | $94,184 | 7 | $70 | $330,762 |
| Strategy3_D_Enhanced | MNQ | 0.84 | 1 | $20 | $76,426 | 5 | $69 | $384,103 |
| Strategy39 | MNQ | 0.35 | 4 | $15 | $151,165 | 25 | $69 | $943,939 |
| Strategy50i | MNQ | 0.59 | 6 | $14 | $83,248 | 40 | $69 | $549,985 |
| Strategy51 | MES | 0.76 | 5 | $15 | $68,134 | 31 | $68 | $421,334 |
| AutoStrategy97 | MNQ | 0.31 | 1 | $42 | $427,826 | 2 | $66 | $855,643 |
| AutoStrategy98 | MES | 0.87 | 5 | $15 | $59,515 | 29 | $63 | $345,763 |
| Strategy732023to2024v3 | MNQ | 0.19 | 1 | $39 | $663,078 | 2 | $62 | $1,329,331 |
| Strategy732023to2024v3 | MES | 0.30 | 1 | $38 | $392,883 | 2 | $60 | $788,347 |
| Strategy1_Enhanced | MNQ | 0.64 | 2 | $15 | $79,338 | 11 | $60 | $435,629 |
| Strategy30 | MES | 0.64 | 4 | $15 | $83,115 | 21 | $59 | $436,139 |
| Strategy50a1 | MES | 0.63 | 4 | $14 | $73,996 | 24 | $59 | $442,814 |
| Strategy84filter | MNQ | 0.75 | 2 | $14 | $65,015 | 11 | $58 | $357,977 |
| Claude37 | MNQ | 0.55 | 4 | $13 | $81,566 | 24 | $57 | $492,820 |
| Strategy42_A_Enhanced | MES | 0.76 | 6 | $13 | $59,808 | 34 | $54 | $339,380 |
| Strategy52aRevised | MNQ | 0.75 | 3 | $13 | $58,612 | 17 | $53 | $331,711 |
| Strategy13 | MNQ | 0.62 | 1 | $15 | $76,276 | 5 | $52 | $383,040 |
| Strategy49 | MNQ | 0.66 | 3 | $15 | $81,070 | 13 | $49 | $350,922 |
| keyed 1 Enhanced | MNQ | 0.51 | 3 | $13 | $89,477 | 15 | $49 | $447,362 |
| Strategy5 | MES | 0.62 | 4 | $10 | $58,450 | 24 | $46 | $350,293 |
| Strategy46e | MNQ | 0.50 | 3 | $14 | $95,675 | 13 | $44 | $414,120 |
| keyed 120a (June) | MNQ | 0.55 | 2 | $20 | $124,477 | 6 | $44 | $373,723 |
| Strategy44_Enhanced | MNQ | 0.69 | 3 | $12 | $59,088 | 15 | $44 | $295,489 |
| CHAuthorityVWAP_Simple_Fixed | MNQ | 0.79 | 3 | $13 | $59,525 | 13 | $43 | $257,015 |
| Strategy56 | MES | 0.91 | 3 | $15 | $58,075 | 11 | $42 | $213,119 |
| AutoStrategy90 | MNQ | 0.27 | 1 | $27 | $315,055 | 2 | $42 | $630,243 |
| Strategy24 | MNQ | 0.43 | 2 | $12 | $97,596 | 9 | $41 | $439,304 |
| keyed 210A | MNQ | 0.69 | 2 | $16 | $82,214 | 6 | $38 | $246,974 |
| keyed 120a (June) | MES | 0.61 | 2 | $13 | $73,405 | 8 | $38 | $293,909 |
| Strategy77c_A_Enhanced | MES | 0.38 | 5 | $8 | $76,064 | 31 | $37 | $471,631 |
| AutoStrategy88 | MNQ | 0.45 | 1 | $11 | $74,209 | 5 | $36 | $370,946 |
| keyed 210B | MNQ | 0.61 | 1 | $10 | $53,348 | 5 | $35 | $267,534 |
| Strategy15c_Enhanced | MNQ | 0.37 | 3 | $9 | $87,877 | 15 | $34 | $438,914 |
| Strategy31 | MNQ | 0.75 | 1 | $15 | $61,720 | 3 | $32 | $185,565 |
| Strategy42_A_Enhanced | MNQ | 0.52 | 3 | $8 | $53,829 | 16 | $32 | $287,401 |
| AutoStrategy33 | MNQ | 0.33 | 2 | $9 | $97,371 | 9 | $30 | $438,315 |
| Strategy82 | MNQ | 0.60 | 3 | $9 | $50,738 | 14 | $30 | $236,305 |
| Strategy63c | MES | 1.39 | 7 | $9 | $22,899 | 30 | $29 | $99,096 |
| Strategy1_Enhanced | MES | 0.51 | 2 | $9 | $57,356 | 9 | $28 | $257,806 |
| Strategy69 | MNQ | 0.92 | 2 | $8 | $28,142 | 10 | $27 | $139,761 |
| Strategy42 | MNQ | 0.46 | 2 | $10 | $76,605 | 7 | $27 | $268,323 |
| Strategy3 | MNQ | 0.61 | 1 | $17 | $89,179 | 2 | $27 | $178,690 |
| Strategy9 | MES | 0.72 | 1 | $8 | $35,180 | 5 | $27 | $176,479 |
| Strategy50d | MES | 0.78 | 3 | $6 | $25,982 | 18 | $26 | $155,845 |
| Strategy47 | MES | 1.01 | 4 | $7 | $24,195 | 20 | $25 | $118,259 |
| Strategy52aRevised | MES | 0.80 | 3 | $7 | $30,072 | 15 | $25 | $149,655 |
| Strategy30 | MNQ | 0.38 | 2 | $8 | $70,836 | 9 | $25 | $318,836 |
| Strategy60 | MES | 0.71 | 1 | $8 | $37,840 | 4 | $25 | $151,629 |
| Strategy6_B_Enhanced | MNQ | 0.62 | 1 | $8 | $42,842 | 4 | $24 | $171,397 |
| Strategy94v3 | MNQ | 0.64 | 1 | $8 | $40,247 | 4 | $24 | $162,136 |
| Strategy28 | MNQ | 0.37 | 1 | $7 | $57,867 | 5 | $24 | $289,418 |
| Strategy62 | MNQ | 0.45 | 2 | $9 | $65,782 | 7 | $23 | $230,455 |
| AutoStrategy63 | MNQ | 0.44 | 3 | $6 | $46,569 | 15 | $22 | $232,660 |
| Strategy57 | MNQ | 0.64 | 2 | $6 | $31,502 | 10 | $22 | $157,319 |
| Strategy41a | MES | 0.27 | 3 | $6 | $75,460 | 14 | $20 | $352,975 |
| Strategy9_Enhanced | MES | 0.49 | 2 | $8 | $55,798 | 7 | $20 | $195,690 |
| AutoStrategy78 | MNQ | 0.38 | 1 | $7 | $59,276 | 4 | $20 | $237,465 |
| Strategy3_D_Enhanced | MES | 0.62 | 1 | $9 | $45,681 | 3 | $20 | $137,402 |
| Strategy8 | MNQ | 0.42 | 1 | $12 | $93,924 | 2 | $19 | $187,866 |
| Strategy3_C_Enhanced | MES | 0.78 | 1 | $8 | $33,796 | 3 | $19 | $101,760 |
| Strategy91 | MES | 0.29 | 2 | $8 | $95,717 | 6 | $18 | $287,360 |
| Strategy50d | MNQ | 0.51 | 2 | $5 | $30,490 | 11 | $18 | $167,729 |
| keyed 134 | MNQ | 0.52 | 2 | $7 | $44,935 | 7 | $18 | $157,326 |
| Strategy32 | MES | 0.43 | 2 | $5 | $38,708 | 10 | $18 | $193,537 |
| Strategy12 | MNQ | 0.43 | 1 | $12 | $88,926 | 2 | $17 | $178,226 |
| Strategy61d | MES | 0.44 | 4 | $5 | $36,487 | 20 | $17 | $181,995 |
| AutoStrategy78 | MES | 0.44 | 1 | $5 | $36,551 | 5 | $17 | $183,168 |
| keyed 159 | MNQ | 0.67 | 1 | $5 | $24,249 | 5 | $17 | $120,696 |
| Strategy3_C_Enhanced | MNQ | 0.59 | 1 | $10 | $55,346 | 2 | $16 | $111,017 |
| Strategy90 | MES | 0.33 | 8 | $3 | $32,594 | 55 | $16 | $227,563 |
| Strategy59 | MES | 0.37 | 2 | $4 | $34,786 | 11 | $15 | $191,477 |
| keyed 3 Enhanced (July) | MNQ | 0.50 | 1 | $10 | $64,036 | 2 | $15 | $128,482 |
| CHAuthorityVWAP_Simple_Fixed | MES | 0.59 | 2 | $4 | $23,835 | 10 | $15 | $118,715 |
| Strategy45 | MNQ | 0.32 | 2 | $5 | $48,826 | 9 | $15 | $219,768 |
| AutoStrategy97 | MES | 0.19 | 1 | $15 | $254,304 | 1 | $15 | $254,304 |
| Strategy3_A_Enhanced | MES | 0.60 | 1 | $5 | $25,561 | 4 | $14 | $102,442 |
| Strategy56c | MNQ | 0.58 | 1 | $7 | $35,979 | 3 | $14 | $108,033 |
| Strategy3_B_Enhanced | MES | 0.42 | 1 | $6 | $46,841 | 3 | $13 | $140,635 |
| AIStrategy6ShortandLong | MNQ | 0.55 | 1 | $8 | $47,799 | 2 | $13 | $95,325 |
| Strategy66b | MES | 0.30 | 3 | $3 | $37,736 | 16 | $13 | $201,168 |
| Strategy64c | MNQ | 0.54 | 2 | $4 | $26,528 | 8 | $12 | $105,969 |
| Strategy50 | MES | 0.36 | 2 | $4 | $39,295 | 8 | $12 | $157,120 |
| Strategy59 | MNQ | 0.30 | 2 | $5 | $54,138 | 7 | $12 | $189,685 |
| Strategy84filter | MES | 0.50 | 2 | $5 | $37,997 | 6 | $12 | $114,023 |
| Strategy2 | MES | 0.36 | 2 | $5 | $49,366 | 6 | $12 | $148,131 |
| Strategy9 | MNQ | 0.38 | 1 | $7 | $60,881 | 2 | $11 | $121,948 |
| Strategy3_A_Enhanced | MNQ | 0.44 | 1 | $6 | $39,391 | 3 | $11 | $118,374 |
| Strategy61d | MNQ | 0.28 | 2 | $3 | $33,750 | 11 | $11 | $185,904 |
| Strategy63c | MNQ | 0.48 | 3 | $3 | $24,402 | 13 | $11 | $107,065 |
| Strategy7202122 | MES | 0.38 | 1 | $5 | $42,648 | 3 | $11 | $127,996 |
| keyed 115 | MES | 0.57 | 1 | $5 | $26,991 | 3 | $11 | $81,137 |
| keyed 120a Enhanced (July) | MNQ | 0.28 | 1 | $5 | $56,279 | 3 | $11 | $168,904 |
| Strategy87 | MNQ | 0.59 | 3 | $3 | $14,502 | 17 | $10 | $81,957 |
| Strategy29 | MNQ | 0.25 | 1 | $5 | $63,276 | 3 | $10 | $189,987 |
| AutoStrategy47 | MNQ | 0.14 | 1 | $7 | $162,730 | 2 | $10 | $325,706 |
| keyed 2 Enhanced | MNQ | 0.95 | 2 | $4 | $13,236 | 7 | $9 | $46,516 |
| Strategy60a | MNQ | 0.42 | 1 | $6 | $47,685 | 2 | $9 | $95,385 |
| Strategy94v3 | MES | 0.46 | 1 | $3 | $21,359 | 4 | $9 | $86,033 |
| keyed 5 Enhanced | MES | 0.50 | 1 | $3 | $18,136 | 4 | $8 | $72,554 |
| Strategy253 | MNQ | 0.14 | 4 | $2 | $45,305 | 25 | $8 | $282,924 |
| Strategy53 | MNQ | 0.73 | 1 | $3 | $11,921 | 4 | $8 | $48,066 |
| Strategy108v2_B_Enhanced | MES | 0.62 | 150+ | $8 | $40,832 | 150+ | $8 | $40,832 |
| AutoStrategy67 | MNQ | 0.35 | 1 | $5 | $44,778 | 2 | $8 | $89,595 |
| Strategy56 | MNQ | 0.36 | 1 | $3 | $28,786 | 3 | $7 | $86,398 |
| AutoStrategy90 | MES | 0.15 | 1 | $7 | $153,724 | 1 | $7 | $153,724 |
| Strategy29 | MES | 0.27 | 1 | $3 | $38,561 | 3 | $7 | $115,768 |
| Manus | MES | 0.54 | 2 | $4 | $23,249 | 5 | $7 | $58,195 |
| Strategy77c_A_Enhanced | MNQ | 0.20 | 2 | $3 | $53,368 | 6 | $7 | $160,203 |
| Strategy6 | MES | 0.26 | 1 | $4 | $49,151 | 2 | $6 | $98,348 |
| Strategy90 | MNQ | 0.23 | 2 | $3 | $39,861 | 6 | $6 | $119,601 |
| Strategy49 | MES | 0.33 | 1 | $2 | $16,467 | 5 | $6 | $82,437 |
| Strategy43 | MES | 0.25 | 1 | $3 | $33,277 | 3 | $6 | $99,917 |
| AutoStrategy76 | MNQ | 0.21 | 1 | $4 | $54,620 | 2 | $6 | $109,380 |
| AutoStrategy76 | MES | 0.24 | 1 | $3 | $34,834 | 3 | $5 | $104,698 |
| Strategy72Equities | MES | 0.44 | 2 | $1 | $9,827 | 11 | $5 | $53,934 |
| Strategy62a | MES | 0.58 | 2 | $1 | $7,702 | 11 | $5 | $42,173 |
| AutoStrategy67 | MES | 0.38 | 1 | $3 | $27,128 | 2 | $5 | $54,319 |
| AutoStrategy47 | MES | 0.08 | 1 | $3 | $125,396 | 2 | $5 | $250,839 |
| Strategy41 | MES | 0.70 | 2 | $2 | $11,884 | 5 | $4 | $29,884 |
| Strategy0_A_Enhanced | MNQ | 0.55 | 2 | $1 | $8,720 | 8 | $4 | $35,362 |
| Manus | MNQ | 0.35 | 1 | $2 | $18,226 | 3 | $4 | $54,781 |
| Strategy2v2 | MNQ | 0.29 | 1 | $2 | $19,609 | 3 | $4 | $58,997 |
| Strategy63a | MNQ | 0.38 | 2 | $1 | $13,011 | 7 | $4 | $46,572 |
| Strategy60a | MES | 0.40 | 1 | $4 | $28,954 | 1 | $4 | $28,954 |
| Strategy106_A_Enhanced | MNQ | 0.19 | 1 | $4 | $59,614 | 1 | $4 | $59,614 |
| Strategy49_A_Enhanced | MES | 0.25 | 2 | $1 | $13,951 | 9 | $3 | $62,800 |
| Strategy69a | MES | 0.39 | 1 | $1 | $9,561 | 4 | $3 | $38,218 |
| AutoStrategy94 | MES | 0.05 | 1 | $3 | $192,883 | 1 | $3 | $192,883 |
| Strategy10 | MNQ | 0.19 | 1 | $3 | $48,385 | 1 | $3 | $48,385 |
| Strategy14_B_Enhanced | MNQ | 0.33 | 1 | $1 | $12,266 | 3 | $3 | $36,807 |
| Strategy62a | MNQ | 0.33 | 1 | $1 | $7,752 | 5 | $3 | $39,056 |
| AutoStrategy92 | MES | 0.05 | 1 | $3 | $170,493 | 1 | $3 | $170,493 |
| AutoStrategy88 | MES | 0.14 | 1 | $2 | $43,316 | 2 | $3 | $86,624 |
| Strategy63e | MNQ | 0.55 | 2 | $1 | $7,079 | 6 | $2 | $21,190 |
| AutoStrategy81 | MES | 0.08 | 1 | $2 | $93,806 | 1 | $2 | $93,806 |
| Strategy11 | MES | 0.17 | 1 | $2 | $40,791 | 1 | $2 | $40,791 |
| Strategy14_A_Enhanced | MNQ | 0.41 | 1 | $1 | $8,332 | 3 | $2 | $24,982 |
| Strategy14_B_Enhanced | MES | 0.34 | 1 | $1 | $8,360 | 3 | $2 | $25,052 |
| Strategy46 | MES | 0.10 | 1 | $1 | $17,968 | 5 | $2 | $89,840 |
| Strategy13 | MES | 0.11 | 1 | $2 | $45,452 | 1 | $2 | $45,452 |
| AutoStrategy63 | MES | 0.16 | 1 | $1 | $19,538 | 2 | $2 | $39,082 |
| Strategy50g1 | MES | 0.24 | 1 | $1 | $7,302 | 4 | $2 | $29,259 |
| Strategy63h | MES | 0.22 | 3 | $1 | $8,639 | 11 | $2 | $31,740 |
| Strategy8 | MES | 0.08 | 1 | $1 | $55,355 | 1 | $1 | $55,355 |
| Strategy57 | MES | 0.26 | 1 | $1 | $8,195 | 3 | $1 | $24,568 |
| Strategy44_Enhanced | MES | 0.21 | 1 | $1 | $9,925 | 3 | $1 | $29,802 |
| Strategy63g | MNQ | 0.24 | 2 | $1 | $9,535 | 5 | $1 | $23,861 |
| Strategy87 | MES | 0.28 | 2 | $1 | $7,053 | 6 | $1 | $21,170 |
| Strategy63a | MES | 0.69 | 1 | $0 | $1,950 | 4 | $1 | $7,894 |
| Strategy47_C_Enhanced | MES | 0.38 | 1 | $1 | $4,698 | 3 | $1 | $14,060 |
| AutoStrategy72 | MNQ | 0.10 | 1 | $1 | $37,232 | 1 | $1 | $37,232 |
| Strategy14 | MES | 0.09 | 1 | $1 | $40,858 | 1 | $1 | $40,858 |
| Strategy14_A_Enhanced | MES | 0.47 | 1 | $1 | $4,367 | 2 | $1 | $8,721 |
| keyed 1 Enhanced | MES | 0.10 | 1 | $1 | $20,461 | 2 | $1 | $40,920 |
| keyed 120a Enhanced (July) | MES | 0.10 | 1 | $1 | $33,752 | 1 | $1 | $33,752 |
| AutoStrategy79 | MNQ | 0.07 | 1 | $1 | $44,401 | 1 | $1 | $44,401 |
| CHAuthorityVWAP_Touch | MNQ | 0.50 | 1 | $1 | $3,970 | 2 | $1 | $7,857 |
| Strategy50i | MES | 0.14 | 1 | $0 | $7,283 | 4 | $1 | $29,092 |
| keyed 3 Enhanced (July) | MES | 0.07 | 1 | $1 | $37,620 | 1 | $1 | $37,620 |
| Strategy41 | MNQ | 0.18 | 1 | $1 | $9,973 | 2 | $1 | $19,990 |
| Strategy63g | MES | 0.31 | 2 | $0 | $4,482 | 5 | $1 | $11,253 |
| Strategy6_A_Enhanced | MNQ | 0.15 | 1 | $1 | $16,433 | 1 | $1 | $16,433 |
| Strategy7202122 | MNQ | 0.03 | 1 | $1 | $70,569 | 1 | $1 | $70,569 |
| Strategy69v2 | MNQ | 0.47 | 1 | $0 | $2,965 | 2 | $1 | $5,925 |
| Strategy81Long | MES | 0.10 | 1 | $0 | $16,180 | 2 | $1 | $32,309 |
| Strategy63h | MNQ | 0.92 | 1 | $0 | $869 | 3 | $1 | $2,582 |
| Strategy79 | MNQ | 0.02 | 1 | $1 | $93,831 | 1 | $1 | $93,831 |
| AutoStrategy79 | MES | 0.06 | 1 | $1 | $25,238 | 1 | $1 | $25,238 |
| Strategy54_Enhanced | MNQ | 0.16 | 1 | $0 | $6,069 | 2 | $0 | $12,141 |
| Strategy63b | MES | 1.03 | 1 | $0 | $554 | 3 | $0 | $1,626 |
| Strategy36 | MES | 0.09 | 1 | $0 | $13,234 | 1 | $0 | $13,234 |
| Strategy69a | MNQ | 0.07 | 1 | $0 | $15,396 | 1 | $0 | $15,396 |
| keyed 134 | MES | 0.09 | 1 | $0 | $11,711 | 1 | $0 | $11,711 |
| Strategy64b | MES | 0.15 | 1 | $0 | $3,959 | 2 | $0 | $7,928 |
| Strategy50g1 | MNQ | 0.06 | 1 | $0 | $14,011 | 1 | $0 | $14,011 |
| Strategy23 | MNQ | 0.03 | 1 | $0 | $23,154 | 1 | $0 | $23,154 |
| Strategy69 | MES | 0.08 | 1 | $0 | $7,834 | 1 | $0 | $7,834 |
| Strategy6_B_Enhanced | MES | 0.03 | 1 | $0 | $21,204 | 1 | $0 | $21,204 |
| AutoStrategy101 | MES | 0.02 | 1 | $0 | $26,750 | 1 | $0 | $26,750 |
| Strategy5_A_Enhanced | MNQ | 0.07 | 1 | $0 | $6,909 | 1 | $0 | $6,909 |
| Strategy94_Enhanced | MNQ | 0.15 | 1 | $0 | $2,834 | 1 | $0 | $2,834 |
| keyed 2 Enhanced | MES | 0.11 | 1 | $0 | $3,474 | 1 | $0 | $3,474 |
| Strategy42_B_Enhanced | MNQ | 0.06 | 1 | $0 | $4,622 | 1 | $0 | $4,622 |
| Strategy42_B_Enhanced | MES | 0.14 | 1 | $0 | $1,898 | 1 | $0 | $1,898 |
| Strategy63f | MNQ | 0.07 | 1 | $0 | $3,521 | 1 | $0 | $3,521 |
| Strategy63e | MES | 0.08 | 1 | $0 | $2,107 | 1 | $0 | $2,107 |
| Strategy28 | MES | 0.00 | 1 | $0 | $34,948 | 1 | $0 | $34,948 |
| Strategy63f | MES | 0.07 | 1 | $0 | $970 | 1 | $0 | $970 |
| AutoStrategy99_Enhanced | MNQ | 0.02 | 1 | $0 | $2,364 | 1 | $0 | $2,364 |
| Strategy63d | MNQ | 0.02 | 1 | $0 | $2,018 | 1 | $0 | $2,018 |
| Strategy54_Enhanced | MES | 0.01 | 1 | $0 | $3,542 | 1 | $0 | $3,542 |

## With the same risk limit for every position

The sizes of the two rules above are set by what the cost model lets each class trade, so a few classes with several contracts at once and long holding times (Strategy25 above all) make up most of the risk. Here every class-market of NQ and ES gets the same limit instead: the largest size whose daily standard deviation does not exceed a cap (no position where one contract exceeds it) and which keeps at least two thirds of the one-contract Sharpe ratio (orders sent at once) or 90% of it with no more than a tenth of the exits late (orders worked over 1, 3 or 10 minutes inside the model's volume limits, as in the section below). The cap is raised until the book's capital (daily standard deviation / 0.5%) reaches 10, 25, 50 and 100 million dollars. Of class-markets of one market whose daily results have a correlation of 0.9 or more only the one with the highest Sharpe ratio is held. **Settings and the screens in the first column use the whole history or the same years: these are in-sample figures, and the section after this one says what to expect instead.**

| Class-markets | Orders | Capital aimed at | Cap: daily sd of one position | Positions (contracts NQ, ES) | Capital at 0.5% a day | Net a day | a year, % of that capital | Sharpe | Before 2024: net a day (Sharpe) | Since 2024: net a day (Sharpe) | Largest drawdown, % of the capital |
|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|
| all that pay at one contract (284) | sent at once | 10 million | $1,907 | 213 (NQ 178, ES 283) | $10.3 million | $8,587 | 21.0% | 2.65 | $4,000 (1.60) | $16,563 (3.97) | 5.3% |
| all that pay at one contract (284) | sent at once | 25 million | $3,725 | 259 (NQ 340, ES 492) | $29.3 million | $21,323 | 18.4% | 2.31 | $9,754 (1.45) | $41,440 (3.37) | 5.8% |
| all that pay at one contract (284) | sent at once | 50 million | $5,821 | 272 (NQ 490, ES 675) | $51.2 million | $33,433 | 16.5% | 2.07 | $14,596 (1.26) | $66,189 (3.05) | 6.3% |
| all that pay at one contract (284) | sent at once | 100 million | $14,211 | 280 (NQ 925, ES 1150) | $118.0 million | $68,570 | 14.6% | 1.85 | $29,125 (1.06) | $137,161 (2.77) | 7.1% |
| all that pay at one contract (218) | worked over 1 minute | 10 million | $2,384 | 187 (NQ 101, ES 172) | $13.2 million | $8,502 | 16.2% | 2.04 | $3,701 (1.27) | $16,839 (2.96) | 6.4% |
| all that pay at one contract (218) | worked over 1 minute | 25 million | $5,821 | 214 (NQ 131, ES 237) | $26.1 million | $14,966 | 14.5% | 1.82 | $6,380 (1.11) | $29,875 (2.65) | 6.3% |
| all that pay at one contract (218) | worked over 1 minute | 50 million: not reached | $22,204 | 218 (NQ 132, ES 267) | $33.2 million | $17,071 | 12.9% | 1.63 | $7,682 (1.01) | $33,375 (2.38) | 6.6% |
| all that pay at one contract (243) | worked over 3 minutes | 10 million | $2,384 | 204 (NQ 156, ES 319) | $14.7 million | $10,780 | 18.5% | 2.33 | $4,977 (1.46) | $20,857 (3.38) | 6.7% |
| all that pay at one contract (243) | worked over 3 minutes | 25 million | $3,725 | 226 (NQ 214, ES 425) | $26.3 million | $18,154 | 17.4% | 2.19 | $8,221 (1.39) | $35,404 (3.17) | 5.3% |
| all that pay at one contract (243) | worked over 3 minutes | 50 million | $9,095 | 240 (NQ 282, ES 729) | $57.1 million | $33,371 | 14.7% | 1.86 | $15,418 (1.18) | $64,548 (2.67) | 6.3% |
| all that pay at one contract (243) | worked over 3 minutes | 100 million: not reached | $54,210 | 243 (NQ 287, ES 1011) | $90.5 million | $45,998 | 12.8% | 1.61 | $21,547 (1.02) | $88,458 (2.34) | 6.4% |
| all that pay at one contract (247) | worked over 10 minutes | 10 million | $2,384 | 205 (NQ 196, ES 362) | $14.5 million | $11,130 | 19.3% | 2.43 | $5,242 (1.55) | $21,354 (3.51) | 7.1% |
| all that pay at one contract (247) | worked over 10 minutes | 25 million | $3,725 | 227 (NQ 289, ES 476) | $26.4 million | $19,586 | 18.7% | 2.36 | $9,070 (1.49) | $37,848 (3.42) | 5.8% |
| all that pay at one contract (247) | worked over 10 minutes | 50 million | $7,276 | 240 (NQ 427, ES 780) | $55.8 million | $36,746 | 16.6% | 2.09 | $17,576 (1.38) | $70,036 (2.96) | 6.5% |
| all that pay at one contract (247) | worked over 10 minutes | 100 million | $17,764 | 246 (NQ 565, ES 1102) | $109.8 million | $64,361 | 14.8% | 1.86 | $31,691 (1.27) | $121,095 (2.60) | 6.8% |
| walk-forward score above zero (157) | sent at once | 10 million | $2,980 | 131 (NQ 151, ES 204) | $12.8 million | $9,400 | 18.5% | 2.34 | $4,877 (1.70) | $17,266 (3.17) | 4.5% |
| walk-forward score above zero (157) | sent at once | 25 million | $4,657 | 148 (NQ 243, ES 283) | $26.1 million | $17,360 | 16.8% | 2.11 | $8,710 (1.51) | $32,402 (2.89) | 4.3% |
| walk-forward score above zero (157) | sent at once | 50 million | $9,095 | 152 (NQ 411, ES 452) | $51.1 million | $31,274 | 15.4% | 1.94 | $15,075 (1.32) | $59,443 (2.71) | 4.9% |
| walk-forward score above zero (157) | sent at once | 100 million | $22,204 | 157 (NQ 724, ES 822) | $111.6 million | $61,493 | 13.9% | 1.75 | $30,176 (1.20) | $115,950 (2.43) | 5.7% |
| walk-forward score above zero (120) | worked over 1 minute | 10 million | $3,725 | 113 (NQ 80, ES 95) | $12.9 million | $7,816 | 15.3% | 1.93 | $3,466 (1.29) | $15,371 (2.72) | 4.7% |
| walk-forward score above zero (120) | worked over 1 minute | 25 million: not reached | $9,095 | 119 (NQ 87, ES 106) | $17.7 million | $9,776 | 13.9% | 1.75 | $4,163 (1.09) | $19,523 (2.54) | 5.8% |
| walk-forward score above zero (138) | worked over 3 minutes | 10 million | $2,980 | 119 (NQ 112, ES 216) | $12.1 million | $8,685 | 18.1% | 2.28 | $4,033 (1.56) | $16,763 (3.18) | 3.9% |
| walk-forward score above zero (138) | worked over 3 minutes | 25 million | $5,821 | 134 (NQ 174, ES 310) | $27.4 million | $17,325 | 15.9% | 2.01 | $7,913 (1.37) | $33,671 (2.80) | 3.9% |
| walk-forward score above zero (138) | worked over 3 minutes | 50 million | $22,204 | 138 (NQ 200, ES 571) | $52.2 million | $28,400 | 13.7% | 1.73 | $13,136 (1.12) | $54,907 (2.46) | 5.3% |
| walk-forward score above zero (138) | worked over 3 minutes | 100 million: not reached | $34,694 | 138 (NQ 200, ES 590) | $56.2 million | $29,204 | 13.1% | 1.65 | $13,232 (1.02) | $56,940 (2.40) | 5.7% |
| walk-forward score above zero (142) | worked over 10 minutes | 10 million | $2,980 | 121 (NQ 128, ES 239) | $12.3 million | $9,011 | 18.4% | 2.32 | $4,345 (1.63) | $17,114 (3.21) | 3.9% |
| walk-forward score above zero (142) | worked over 10 minutes | 25 million | $5,821 | 136 (NQ 221, ES 360) | $29.4 million | $19,155 | 16.4% | 2.07 | $9,157 (1.48) | $36,518 (2.84) | 4.1% |
| walk-forward score above zero (142) | worked over 10 minutes | 50 million | $11,369 | 141 (NQ 318, ES 577) | $56.0 million | $34,052 | 15.3% | 1.93 | $17,491 (1.45) | $62,811 (2.57) | 4.8% |
| walk-forward score above zero (142) | worked over 10 minutes | 100 million | $43,368 | 142 (NQ 382, ES 871) | $103.4 million | $56,241 | 13.7% | 1.73 | $26,904 (1.21) | $107,187 (2.38) | 5.6% |
| walk-forward score of at least 0.3 (71) | sent at once | 10 million | $4,657 | 68 (NQ 131, ES 123) | $13.0 million | $9,455 | 18.3% | 2.31 | $6,047 (2.03) | $15,380 (2.80) | 5.8% |
| walk-forward score of at least 0.3 (71) | sent at once | 25 million | $9,095 | 69 (NQ 233, ES 198) | $25.9 million | $17,067 | 16.6% | 2.09 | $10,716 (1.76) | $28,111 (2.59) | 5.9% |
| walk-forward score of at least 0.3 (71) | sent at once | 50 million | $22,204 | 71 (NQ 416, ES 328) | $56.5 million | $33,128 | 14.8% | 1.86 | $20,960 (1.59) | $54,287 (2.29) | 6.4% |
| walk-forward score of at least 0.3 (71) | sent at once | 100 million | $67,763 | 71 (NQ 718, ES 502) | $102.3 million | $56,424 | 13.9% | 1.75 | $36,595 (1.53) | $90,904 (2.12) | 6.4% |
| walk-forward score of at least 0.3 (50) | worked over 1 minute | 10 million: not reached | $4,657 | 49 (NQ 43, ES 26) | $7.4 million | $4,519 | 15.4% | 1.94 | $2,592 (1.61) | $7,866 (2.45) | 6.1% |
| walk-forward score of at least 0.3 (61) | worked over 3 minutes | 10 million | $4,657 | 59 (NQ 84, ES 130) | $10.5 million | $7,366 | 17.6% | 2.22 | $4,326 (1.88) | $12,644 (2.77) | 5.7% |
| walk-forward score of at least 0.3 (61) | worked over 3 minutes | 25 million: not reached | $34,694 | 61 (NQ 108, ES 207) | $24.5 million | $14,951 | 15.4% | 1.93 | $8,772 (1.47) | $25,681 (2.55) | 5.5% |
| walk-forward score of at least 0.3 (63) | worked over 10 minutes | 10 million | $4,657 | 60 (NQ 99, ES 157) | $11.2 million | $8,146 | 18.4% | 2.31 | $5,089 (2.07) | $13,455 (2.79) | 5.8% |
| walk-forward score of at least 0.3 (63) | worked over 10 minutes | 25 million | $11,369 | 62 (NQ 169, ES 308) | $25.5 million | $17,125 | 16.9% | 2.13 | $10,974 (1.94) | $27,806 (2.53) | 5.7% |
| walk-forward score of at least 0.3 (63) | worked over 10 minutes | 50 million | $67,763 | 63 (NQ 208, ES 418) | $53.0 million | $30,644 | 14.6% | 1.84 | $18,397 (1.46) | $51,913 (2.36) | 5.2% |
| walk-forward score of at least 0.3 (63) | worked over 10 minutes | 100 million: not reached | $67,763 | 63 (NQ 208, ES 418) | $53.0 million | $30,644 | 14.6% | 1.84 | $18,397 (1.46) | $51,913 (2.36) | 5.2% |
| strongest evidence (12) | sent at once | 10 million | $14,211 | 11 (NQ 43, ES 25) | $10.9 million | $5,124 | 11.9% | 1.50 | $1,785 (0.74) | $10,931 (2.34) | 6.9% |
| strongest evidence (12) | sent at once | 25 million | $34,694 | 12 (NQ 76, ES 45) | $25.8 million | $10,901 | 10.7% | 1.34 | $4,882 (0.82) | $21,367 (1.97) | 8.7% |
| strongest evidence (12) | sent at once | 50 million | $84,703 | 12 (NQ 133, ES 93) | $54.7 million | $20,592 | 9.5% | 1.20 | $9,781 (0.77) | $39,393 (1.71) | 9.9% |
| strongest evidence (12) | sent at once | 100 million | $206,795 | 12 (NQ 173, ES 177) | $108.2 million | $35,533 | 8.3% | 1.04 | $17,794 (0.66) | $66,378 (1.51) | 10.5% |
| strongest evidence (8) | worked over 1 minute | 10 million: not reached | $3,725 | 6 (NQ 5, ES 5) | $1.7 million | $733 | 10.9% | 1.37 | $377 (1.05) | $1,352 (1.82) | 11.1% |
| strongest evidence (11) | worked over 3 minutes | 10 million | $22,204 | 11 (NQ 15, ES 19) | $10.6 million | $4,210 | 10.0% | 1.26 | $2,418 (0.92) | $7,321 (1.71) | 7.8% |
| strongest evidence (11) | worked over 3 minutes | 25 million: not reached | $34,694 | 11 (NQ 15, ES 20) | $12.5 million | $4,711 | 9.5% | 1.20 | $2,674 (0.84) | $8,249 (1.66) | 8.5% |
| strongest evidence (12) | worked over 10 minutes | 10 million | $14,211 | 11 (NQ 30, ES 29) | $10.3 million | $5,095 | 12.4% | 1.57 | $2,697 (1.17) | $9,259 (2.09) | 6.2% |
| strongest evidence (12) | worked over 10 minutes | 25 million | $67,763 | 12 (NQ 39, ES 50) | $27.3 million | $10,598 | 9.8% | 1.23 | $6,260 (0.93) | $18,131 (1.63) | 8.3% |
| strongest evidence (12) | worked over 10 minutes | 50 million: not reached | $67,763 | 12 (NQ 39, ES 50) | $27.3 million | $10,598 | 9.8% | 1.23 | $6,260 (0.93) | $18,131 (1.63) | 8.3% |

"Walk-forward score" is that of the class's first search on that market (README); "strongest evidence" is the README's list. A position of one contract is an integer step: at small caps many classes are left out because one contract is already above the cap; the micros (one tenth) fill that gap, at the micros' own costs.

## What the method earned in years it had not seen

Everything above and below uses settings chosen on the same history. This section does not: for every class the search of its first grid was repeated a year at a time, settings chosen from the earlier years of NQ and ES and read in the
following year (2021 to 2026-11-13; optimizer runs with Standard fills and approximate costs). Each class-market's daily result is divided by the market's average daily range, so that every one counts the same in every year, and the series
are added up with equal weights, one contract of each, no sizes. The author's set-ups and the final choices are read on the same days. The classes came into this folder in the order of an earlier back-test's Sharpe ratio after publication, which
flatters the author's set-ups (and, less, the walk-forward) of the first classes delivered.

| Classes | Market | Class-markets | Walk-forward: Sharpe ratio of the book (mean of the single ones) | The author's set-ups, where they are a set of the grid | Final choices (in sample) | Walk-forward book by year |
|---|---|---:|---:|---:|---:|---|
| author's classes | NQ | 179 | **−0.14** (0.08) | −0.73 (−0.03; 175 class-markets) | 0.90 (0.46) | 2021 0.18, 2022 −1.56, 2023 0.92, 2024 0.11, 2025 −0.06, 2026 −0.44 |
| author's classes | ES | 179 | **−1.17** (−0.25) | −1.62 (−0.53; 175 class-markets) | 0.11 (0.15) | 2021 −1.08, 2022 −2.06, 2023 −0.58, 2024 −0.86, 2025 −1.06, 2026 −1.44 |
| author's classes | NQ and ES | 358 | **−0.72** (−0.09) | −1.28 (−0.28; 350 class-markets) | 0.51 (0.30) | 2021 −0.51, 2022 −1.87, 2023 0.12, 2024 −0.44, 2025 −0.61, 2026 −1.01 |
| all delivered | NQ | 197 | **−0.10** (0.06) | −0.79 (−0.09; 192 class-markets) | 0.95 (0.44) | 2021 0.09, 2022 −1.43, 2023 0.95, 2024 0.19, 2025 0.01, 2026 −0.40 |
| all delivered | ES | 197 | **−1.20** (−0.29) | −1.78 (−0.64; 192 class-markets) | 0.11 (0.10) | 2021 −1.18, 2022 −2.05, 2023 −0.66, 2024 −0.89, 2025 −0.98, 2026 −1.49 |
| all delivered | NQ and ES | 394 | **−0.71** (−0.12) | −1.39 (−0.36; 384 class-markets) | 0.53 (0.27) | 2021 −0.61, 2022 −1.80, 2023 0.09, 2024 −0.42, 2025 −0.53, 2026 −1.01 |

**Side by side.** The author's settings and the optimized ones of a class take partly different trades (mean correlation of their daily results in the walk-forward: NQ 0.30, ES 0.30). With every series scaled to the same risk, half of it in each, the walk-forward book of the author's classes has a Sharpe ratio of 0.16 on NQ (0.49 the walk-forward sets alone, −0.24 the author's set-ups alone); −2.78 on ES (−1.49 the walk-forward sets alone, −4.02 the author's set-ups alone). Running both versions side by side therefore adds contracts that do not all trade at the same time; where it also adds risk-adjusted return (NQ) it is worth doing.

**Choosing the classes as well.** Taken over every class the walk-forward earns nothing, because most of the author's classes have no edge after costs. Do the classes that did well in their own walk-forward years go on doing well? Each year from 2023 on, the class-markets are held whose walk-forward Sharpe ratio of the earlier years (2021 on) reaches a threshold, all with the same risk, and read in that year; nothing of that year has a part in the settings or in the choice of classes. 341 of 394 class-markets; left out are those whose optimizer run beats their own final run by more than 1.0 of Sharpe ratio (fill artifacts: LivermoreStrategy ES, LivermoreStrategy NQ, Strategy106 ES, Strategy106 NQ, Strategy3v2 ES, Strategy3v2 NQ, Strategy67min12 ES, Strategy67min14 ES) and 34 whose risk in 2021 is below a hundredth of the market's daily range (targets of a few ticks). The ranks of the early (2021 and 2022) and of the later Sharpe ratios (2023 on) have a correlation of 0.29 on NQ and 0.33 on ES (172 and 169 class-markets), so the good ones persist to a degree.

| Market | Held when the earlier walk-forward Sharpe ratio is | Class-markets held in 2023, 2024, 2025, 2026 | Sharpe ratio of the book 2023 to 2026-11-13 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---:|---:|---:|---:|---:|
| NQ | anything (all) | 172, 172, 172, 172 | **0.16** | 0.88 | 0.39 | −0.18 | −0.55 |
| NQ | at least 0.0 | 86, 90, 91, 92 | **0.50** | 0.79 | 1.12 | 0.48 | −0.39 |
| NQ | at least 0.3 | 55, 57, 57, 55 | **0.65** | 0.83 | 1.37 | 0.92 | −0.59 |
| NQ | at least 0.5 | 44, 39, 42, 36 | **0.58** | 0.61 | 1.13 | 1.01 | −0.44 |
| NQ | at least 1.0 | 16, 13, 11, 6 | **1.38** | 1.99 | 1.40 | 1.07 | 1.12 |
| ES | anything (all) | 169, 169, 169, 169 | **−1.53** | −1.56 | −1.28 | −1.25 | −2.08 |
| ES | at least 0.0 | 62, 59, 63, 63 | **−0.44** | −0.88 | −0.38 | −0.08 | −0.41 |
| ES | at least 0.3 | 39, 28, 28, 24 | **−0.45** | −0.30 | −1.19 | −0.20 | −0.14 |
| ES | at least 0.5 | 23, 22, 15, 9 | **0.20** | 0.06 | 0.28 | −0.17 | 0.75 |
| ES | at least 1.0 | 7, 3, 2, 2 | **0.58** | 0.13 | 1.30 | −0.28 | 4.33 |
| NQ and ES | anything (all) | 341, 341, 341, 341 | **−0.74** | −0.39 | −0.51 | −0.75 | −1.38 |
| NQ and ES | at least 0.0 | 148, 149, 154, 155 | **0.13** | 0.10 | 0.58 | 0.26 | −0.43 |
| NQ and ES | at least 0.3 | 94, 85, 85, 79 | **0.29** | 0.38 | 0.61 | 0.61 | −0.53 |
| NQ and ES | at least 0.5 | 67, 61, 57, 45 | **0.48** | 0.46 | 0.94 | 0.76 | −0.23 |
| NQ and ES | at least 1.0 | 23, 16, 13, 8 | **1.28** | 1.20 | 1.67 | 0.98 | 1.41 |

Read with the same caution: optimizer runs, approximate costs, Standard fills, one path of four years; the thresholds were looked at side by side. On NQ a choice by earlier years has earned a Sharpe ratio between about 0.5 and 1.4, on ES next to nothing. That is the figure to have in mind when reading the in-sample books of this page.

The step from the final choices to the walk-forward is the price of choosing with the whole history in view. On ES the walk-forward book earns nothing or loses, so the ES (and MES) figures of this folder rest on the in-sample choice far more than the NQ figures do.

## More contracts without larger orders

A class can run on neighbouring bar periods side by side, each chart with a part of the contracts: the orders then come at different minutes. Test inside the first grids of 12 classes of this folder, walk-forward (settings chosen from the earlier years of NQ and ES, read in the following year; optimizer runs, approximate costs; range-normalized Sharpe ratio, mean over classes and over NQ and ES): the chosen set alone 0.30, the chosen set on its own and on the two neighbouring bar periods of the grid, a third of the contracts each, 0.31; the chosen set and all its neighbours 0.26; five different neighbourhoods 0.27; all bar periods of the grid 0.21. Spreading over the two neighbouring bar periods costs no risk-adjusted return in this test, and it spreads the orders over three clocks; spreading further does cost some.

The single pages of the author's classes (linked from the [README](README.md) and the [catalogue](../CATALOGUE.md)) give, for every class and market, these sizes with the result at each and the share of orders above the participation limit at one contract.
