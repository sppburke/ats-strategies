# The optimized ATS strategies as one book

Written 2026-12-01 09:22 Central by the study's generator (`book_page.py`). Every delivered Optimized version (the author's open-source classes and the open-source replicas of the
keyed strategies), held side by side at sizes the study's cost model computes. It asks one question: how much capital could the set carry, in the model.

## What this page says about 50 million dollars

- **Orders sent at once, every position inside the model's own participation limit: $7.7 million** (63 positions on NQ and ES, $2,997 a day, Sharpe 1.24, before 2024 0.23; 15% of 50 million). With the tested candidate of each class and market that suits the limit best: $10.2 million (87 positions, $3,833 a day, Sharpe 1.19). On the micros instead: $0.30 million and $0.36 million. This is what the model's participation rule allows, not a demonstrated capacity.
- **The sizes that keep 90% of the one-contract Sharpe ratio are no capacity**, although their volatility equivalent is $1,026.6 million: 246 of the 286 positions are larger than their participation limit, and Strategy25 alone (150 an entry on NQ, limit 0, 150 an entry on ES, limit 0, up to five entries at once, so 750 contracts on each) brings 75% of the net result and 92% of the variance.
- **With the same risk limit for every position 50 million are reached** with 270 positions sent at once ($32,909 a day, Sharpe 2.07; sizes without regard to the participation limit) and with 245 positions whose orders are worked over ten minutes inside the model's volume limits ($37,099 a day, Sharpe 2.12, before 2024 1.40). The classes have no setting that works an order: a program that slices orders would have to be built, and the replay of such orders is a model too.
- **In sample.** All settings were chosen on the same history. Settings chosen from earlier years and read in later ones earned nothing as a whole; chosen classes did better on NQ (section "What settings chosen from earlier years earned in later ones").
- **Not verified by anything on this page:** real fills and the place in the queue, the impact of the versions' orders on each other, margin, and whether the prices of the last eight years say anything about the next. The capacity model itself was set up with another criterion (80% of the gross dollars and 90% of the gross Sharpe ratio kept on sessions not used for fitting, `CAPACITY_MODEL.md` of the study); the tables here keep a share of the net Sharpe ratio on the same history.

## How to read it

- *Size* is the number of contracts up to which the cost model (fees, half-spread, market impact; not measurements of real fills) keeps 90% or two thirds of the one-contract Sharpe ratio.
- *Capital* is the account size at which the daily standard deviation of the position or of the whole book is 0.5% of it. It is a historical volatility equivalent, not a margin or a tested account size. The
  book's capital is smaller than the sum of the single ones because most strategies' days are nearly uncorrelated (mean correlation 0.04). Some are not: the largest correlation is 1.00 (versions that are nearly the same strategy, held twice in these two tables; the
  section with the same risk limit holds only one of such a pair), and where one class makes most of the risk the book's Sharpe ratio is below that of many of its parts.
- *Most contracts at one moment*: the largest sum of long and short contracts, and in brackets the largest net number, which is reached at a moment of its own.
- Not in the book: Strategy253 (all trades on or after 2026-06-16), Strategy33 (all trades on or after 2025-11-24), Strategy34 (all trades on or after 2025-11-27), Strategy35 (all trades on or after 2025-11-27), Strategy37 (all trades on or after 2025-11-24), Strategy38 (all trades on or after 2025-12-15), Strategy65 (all trades on or after 2025-11-25), Strategy65rev (all trades on or after 2025-11-24), Strategy66 (all trades on or after 2025-12-08), Strategy71Energy (all trades on or after 2025-11-26), Strategy71Equities (all trades on or after 2025-11-24), Strategy71Metals (all trades on or after 2025-12-21), Strategy72Equities (all trades on or after 2025-12-15), Strategy74 (all trades on or after 2025-11-23), Strategy76 (all trades on or after 2025-11-23), Strategy81Long (all trades on or after 2025-11-26), Strategy85v3 (its signal is an artifact of two back-adjusted series), Strategy89 (all trades on or after 2025-11-26), Strategy89_Enhanced (all trades on or after 2025-11-26), Strategy91 (a position held for years). The first kind has idle years that would make its daily standard deviation, and every size rule that uses it, far too small.
- Not in the book either, market by market, because the gross profit of the delivered settings there depends on the order of prices inside single minutes (a sensitivity test: trades opened and closed at one exported time stamp, followed through the
  one-minute prices, the undecided ones counted as losses; the README says how; since 2026-12-01, 06:45; all three lose after costs anyway): NQ: WyckoffStrategy; MNQ: Strategy101, WyckoffStrategy.
- A market on which the delivered settings do not pay at one contract is left out of the tables of sizes and of the section with the same risk limit (the row of best tested candidates and the worked orders are judged by their own results): that screen, like the settings themselves, uses the whole history (hindsight). Net results are after the modeled costs at
  that size, per session day, idle days included.
- **What it does not show.** The settings were chosen on the same history (2019-01-02 to 2026-11-13; MNQ from 2019-05-06, MES from 2021-12-01), so the figures are not out-of-sample. Most of the
  result falls in 2024 to 2026 (the tables give both periods). Most sizes exceed the model's own participation limit (at most 10% of the entries and of the market and stop exits larger than a share of the
  minute's forecast volume): the rows about that limit show what is left inside it (one takes for every class-market the smaller of the limit's size and its most profitable size, one cuts the two-thirds sizes to the limit). The orders that one version sends to
  the same side in the same minute (a reversal's two orders for example) are priced as one order; orders of different versions are priced separately, so the impact they would have on each other is not in the figures. Working larger orders over several minutes means other fills and another result (a section of its own below). Margin is not modeled. The mini book and the micro book are alternatives: they trade the same
  two indices by the same rules (a class that reads volume can take other trades on a micro than on its mini). A size of 150 is the largest the model searched: such a position keeps its share of the Sharpe ratio there. Nothing here is advice.

## NQ and ES

| Size rule | Class-markets | Sum of the single capitals | Book: net a day | Sharpe | Before 2024: net a day (Sharpe) | Since 2024: net a day (Sharpe) | Book: capital at 0.5% a day | Largest drawdown | Mean (largest) correlation of days | Most contracts at one moment, long plus short (largest net, at its own moment) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 90% of the Sharpe ratio kept | 286 | $1,323,499,619 | $250,422 | 0.77 | $157,570 (0.61) | $411,882 (1.00) | $1,026,603,510 | $111,672,767 | 0.04 (1.00) | NQ 1117 (net 1109), ES 1158 (net 1138) |
| two thirds kept | 286 | $2,477,905,495 | $423,475 | 0.99 | $213,257 (0.68) | $789,021 (1.38) | $1,357,325,213 | $115,881,475 | 0.04 (1.00) | NQ 2287 (net 2185), ES 2590 (net 2488) |
| within the participation limit, each class-market at the smaller of its limit size and its most profitable size | 63 | $20,941,943 | $2,997 | 1.24 | $441 (0.23) | $7,441 (2.39) | $7,665,609 | $606,276 | 0.04 (0.79) | NQ 15 (net 15), ES 58 (net 54) |
| two thirds kept, cut to the participation limit | 63 | $19,341,548 | $2,911 | 1.32 | $521 (0.31) | $7,067 (2.46) | $7,014,993 | $485,898 | 0.04 (0.79) | NQ 15 (net 15), ES 49 (net 49) |
| within the participation limit, the best tested candidate of each class and market for that size | 87 | $27,135,351 | $3,833 | 1.19 | $1,051 (0.42) | $8,670 (2.10) | $10,207,037 | $803,872 | 0.04 (0.79) | NQ 17 (net 17), ES 70 (net 62) |

The last row takes, for every class and market, the candidate of the final comparison that nets most a day at the smaller of the limit's size and its most profitable size (named on the class's page with its settings): (for 7 of the 87 positions the delivered version itself does not pay at one contract) keyed 115 NQ `s2c` (delivered: `s1c`) 2 contracts, $486 a day; keyed 115 ES `s2c` (delivered: `s1c`) 8 contracts, $360 a day; Strategy3_C_Enhanced ES `s1b` 5 contracts, $207 a day; Strategy61b ES `s1` 2 contracts, $136 a day; Strategy3_A_Enhanced ES `s1h` 5 contracts, $134 a day; Strategy3_C_Enhanced NQ `s1b` 1 contract, $125 a day; Strategy15c_Enhanced ES `s2` 3 contracts, $120 a day; keyed 159 NQ `s2c` 3 contracts, $119 a day; Strategy42_A_Enhanced ES `s1h` (delivered: `s2`) 9 contracts, $119 a day; keyed 134 NQ `s1c` 3 contracts, $106 a day; AIStrategy9LongandShort ES `s1` (delivered: `s2`) 1 contract, $99 a day; Strategy9_Enhanced ES `s1b` 2 contracts, $91 a day; Strategy3_B_Enhanced ES `s1b` 1 contract, $83 a day; Strategy3_D_Enhanced ES `s1c` (delivered: `s1h`) 2 contracts, $81 a day; and 73 smaller ones.

**Towards 50 million dollars.** The book at sizes between the two rules (geometric steps from the 90% size to the two-thirds size of every class-market):

| Sizes | Capital at 0.5% a day | Net a day | a year, % of that capital | Sharpe | Net a day since 2024 | Sharpe since 2024 | Largest drawdown, % of the capital |
|---|---:|---:|---:|---:|---:|---:|---:|
| 90% rule | $1,026,603,510 | $250,422 | 6.1% | 0.77 | $411,882 | 1.00 | 10.9% |
| a quarter of the way | $1,051,318,558 | $270,007 | 6.5% | 0.82 | $451,449 | 1.06 | 10.5% |
| half way | $1,105,350,348 | $306,375 | 7.0% | 0.88 | $526,799 | 1.17 | 9.9% |
| three quarters | $1,190,241,711 | $354,781 | 7.5% | 0.95 | $631,232 | 1.28 | 9.1% |
| two-thirds rule | $1,357,325,213 | $423,475 | 7.9% | 0.99 | $789,021 | 1.38 | 8.5% |

The volatility equivalent passes 50 million at the sizes "90% rule", far above what the participation limit allows (first section of this page): these rows show how the Sharpe ratio and the capital move with size, not what could be traded.

**Only where the evidence is strongest** (the class-markets of the author's classes whose walk-forward score in the first search and whose mean score over five neighbouring bar lengths (four for Strategy40) are both at least 0.5, listed in the [README](README.md); chosen with those tests in view, so these figures are still in sample): AutoStrategy101 NQ, AutoStrategy55 NQ, AutoStrategy77 ES, AutoStrategy77 NQ, AutoStrategy78 NQ, CHAuthorityVWAP_Simple_Fixed ES, Strategy1 NQ, Strategy13 NQ, Strategy14 NQ, Strategy25 ES, Strategy25 NQ, Strategy3 NQ, Strategy40 NQ, Strategy57 ES, Strategy57 NQ, Strategy6 NQ, Strategy61b ES, Strategy63f NQ, Strategy63g ES, Strategy63g NQ, Strategy83b NQ, Strategy9_Enhanced NQ.

| Sizes | Class-markets | Capital at 0.5% a day | Net a day | a year, % of that capital | Sharpe | Net a day since 2024 | Sharpe since 2024 | Largest drawdown, % of the capital |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 90% rule | 22 | $954,790,698 | $195,631 | 5.2% | 0.65 | $301,292 | 0.80 | 11.8% |
| a quarter of the way | 22 | $957,753,314 | $199,154 | 5.2% | 0.66 | $307,399 | 0.81 | 11.7% |
| half way | 22 | $963,541,666 | $205,782 | 5.4% | 0.68 | $319,215 | 0.84 | 11.5% |
| three quarters | 22 | $972,181,414 | $214,411 | 5.6% | 0.70 | $334,983 | 0.87 | 11.2% |
| two-thirds rule | 22 | $987,360,062 | $226,518 | 5.8% | 0.73 | $357,590 | 0.91 | 10.8% |

| Strategy | Market | Sharpe at one contract | Size (90%) | Net a day | Capital | Size (two thirds) | Net a day | Capital |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy25 | NQ | 0.64 | 150+ | $118,137 | $648,421,694 | 150+ | $118,137 | $648,421,694 |
| Strategy25 | ES | 0.69 | 150+ | $68,514 | $341,716,355 | 150+ | $68,514 | $341,716,355 |
| AutoStrategy83 | NQ | 0.85 | 20 | $5,514 | $22,753,367 | 150+ | $30,655 | $168,555,247 |
| AutoStrategy83 | ES | 0.61 | 29 | $4,075 | $23,614,660 | 150+ | $17,337 | $121,630,757 |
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
| Strategy62 | NQ | 0.53 | 2 | $99 | $646,531 | 8 | $288 | $2,599,027 |
| keyed 115 | ES | 0.80 | 2 | $110 | $474,987 | 7 | $285 | $1,667,110 |
| Strategy69 | NQ | 1.04 | 2 | $84 | $274,952 | 9 | $278 | $1,243,909 |
| Strategy7202122 | ES | 0.58 | 2 | $123 | $743,390 | 6 | $278 | $2,231,206 |
| Strategy6_B_Enhanced | NQ | 0.71 | 1 | $95 | $422,200 | 4 | $270 | $1,688,554 |
| AutoStrategy90 | ES | 0.29 | 1 | $130 | $1,438,998 | 3 | $270 | $4,317,611 |
| Strategy3 | NQ | 0.65 | 1 | $179 | $875,329 | 2 | $267 | $1,754,959 |
| keyed 4 Enhanced | NQ | 0.41 | 2 | $74 | $621,228 | 10 | $265 | $3,107,873 |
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
| CHAuthorityVWAP_Simple_Fixed | ES | 0.34 | 2 | $20 | $204,728 | 7 | $52 | $715,804 |
| Strategy57 | ES | 0.42 | 2 | $20 | $162,558 | 7 | $50 | $567,700 |
| Strategy50i | ES | 0.25 | 3 | $15 | $214,655 | 13 | $48 | $926,743 |
| AutoStrategy67 | ES | 0.35 | 1 | $27 | $242,883 | 2 | $43 | $486,424 |
| keyed 134 | ES | 0.33 | 2 | $20 | $208,285 | 6 | $43 | $624,926 |
| Strategy48a | NQ | 0.14 | 5 | $42 | $977,530 | 6 | $43 | $1,142,999 |
| Strategy48d | NQ | 0.14 | 5 | $42 | $977,530 | 6 | $43 | $1,142,999 |
| Strategy3 | ES | 0.26 | 1 | $38 | $470,187 | 1 | $38 | $470,187 |
| Strategy2v2 | NQ | 0.29 | 1 | $17 | $189,677 | 3 | $37 | $571,170 |
| Strategy32 | ES | 0.19 | 2 | $19 | $341,085 | 5 | $37 | $852,748 |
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
| Strategy105TheCat | NQ | 0.27 | 1 | $14 | $164,330 | 1 | $14 | $164,330 |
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
| Strategy50f1 | NQ | 0.07 | 1 | $3 | $128,202 | 1 | $3 | $128,202 |
| Strategy48 | NQ | 0.10 | 1 | $3 | $95,751 | 1 | $3 | $95,751 |
| Strategy5_A_Enhanced | NQ | 0.13 | 1 | $3 | $67,836 | 1 | $3 | $67,836 |
| Strategy78c1unlocked | NQ | 0.20 | 1 | $3 | $41,367 | 1 | $3 | $41,367 |
| Strategy732023to2024 | NQ | 0.04 | 1 | $3 | $222,346 | 1 | $3 | $222,346 |
| Strategy63f | NQ | 0.23 | 1 | $2 | $34,462 | 1 | $2 | $34,462 |
| Strategy63d | NQ | 0.29 | 1 | $2 | $18,714 | 2 | $2 | $37,420 |
| Strategy0_A_Enhanced | ES | 0.17 | 1 | $1 | $20,982 | 2 | $2 | $42,055 |
| keyed 3 Enhanced (July) | ES | 0.01 | 1 | $2 | $337,699 | 1 | $2 | $337,699 |
| Strategy42_B_Enhanced | ES | 0.19 | 1 | $2 | $25,343 | 1 | $2 | $25,343 |
| Strategy50f1 | ES | 0.06 | 1 | $1 | $75,763 | 1 | $1 | $75,763 |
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
| Strategy105TheCat | ES | 0.00 | 3 | $0 | $357,257 | 3 | $0 | $357,257 |
| Strategy67min12 | NQ | 0.04 | 1 | $0 | $36,134 | 1 | $0 | $36,134 |
| Strategy50c1rev | NQ | 0.01 | 1 | $0 | $110,652 | 1 | $0 | $110,652 |
| Strategy50c1rev | ES | 0.01 | 1 | $0 | $58,917 | 1 | $0 | $58,917 |

## MNQ and MES

| Size rule | Class-markets | Sum of the single capitals | Book: net a day | Sharpe | Before 2024: net a day (Sharpe) | Since 2024: net a day (Sharpe) | Book: capital at 0.5% a day | Largest drawdown | Mean (largest) correlation of days | Most contracts at one moment, long plus short (largest net, at its own moment) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 90% of the Sharpe ratio kept | 259 | $135,393,139 | $21,365 | 0.73 | $11,891 (0.54) | $36,730 (0.96) | $93,165,801 | $12,835,327 | 0.05 (0.93) | MNQ 1110 (net 1094), MES 1114 (net 1098) |
| two thirds kept | 259 | $261,336,758 | $39,234 | 1.00 | $15,751 (0.60) | $77,319 (1.44) | $124,557,696 | $13,084,984 | 0.05 (0.93) | MNQ 2589 (net 2507), MES 2079 (net 2015) |
| within the participation limit, each class-market at the smaller of its limit size and its most profitable size | 31 | $779,620 | $87 | 0.92 | −$3 (-0.05) | $232 (1.83) | $299,354 | $33,449 | 0.05 (0.58) | MNQ 5 (net 5), MES 23 (net 23) |
| two thirds kept, cut to the participation limit | 31 | $712,563 | $85 | 0.99 | $4 (0.06) | $216 (1.87) | $271,718 | $27,126 | 0.05 (0.58) | MNQ 5 (net 5), MES 21 (net 20) |
| within the participation limit, the best tested candidate of each class and market for that size | 51 | $1,156,942 | $131 | 1.15 | $5 (0.06) | $337 (2.20) | $362,621 | $37,285 | 0.03 (0.81) | MNQ 10 (net 9), MES 29 (net 27) |

The last row takes, for every class and market, the candidate of the final comparison that nets most a day at the smaller of the limit's size and its most profitable size (named on the class's page with its settings): (for 4 of the 51 positions the delivered version itself does not pay at one contract) keyed 115 MNQ `s2c` (delivered: `s1c`) 1 contract, $25 a day; Strategy3_C_Enhanced MES `s1b` 3 contracts, $19 a day; Strategy42_A_Enhanced MES `s1h` (delivered: `s2`) 6 contracts, $14 a day; keyed 115 MES `s1c` 5 contracts, $13 a day; Strategy3_A_Enhanced MES `s1h` 3 contracts, $12 a day; keyed 159 MNQ `s2c` 2 contracts, $9 a day; Strategy3_D_Enhanced MES `s1h` 1 contract, $9 a day; Strategy40 MES `s2` 1 contract, $6 a day; Strategy15c_Enhanced MES `s1h` (delivered: `s2`) 2 contracts, $5 a day; Strategy1_Enhanced MES `s1b` (delivered: `s1`) 1 contract, $5 a day; AutoStrategy67 MNQ `reference` (delivered: `s1b`) 1 contract, $5 a day; Strategy9_Enhanced MES `s1b` 1 contract, $4 a day; keyed 134 MNQ `s1c` 1 contract, $4 a day; Strategy42_A_Enhanced MNQ `reference` (delivered: `s2`) 1 contract, $4 a day; and 37 smaller ones.

The micro contracts start later than the minis: the table counts a day before a market's first data, and a day its data lack, as no result. On the days both micro markets have data (from 2021-12-01):

| Size rule | Days | Net a day | Sharpe | Capital at 0.5% a day |
|---|---:|---:|---:|---:|
| 90% of the Sharpe ratio kept | 1,274 | $23,220 | 0.67 | $109,981,468 |
| two thirds kept | 1,274 | $49,667 | 1.06 | $148,536,724 |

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
| keyed 4 Enhanced | MNQ | 0.66 | 5 | $29 | $155,694 | 28 | $121 | $872,377 |
| Strategy2 | MNQ | 0.77 | 3 | $26 | $116,658 | 18 | $114 | $701,654 |
| Strategy5 | MNQ | 0.74 | 5 | $23 | $109,901 | 33 | $114 | $725,951 |
| AutoStrategy92 | MNQ | 0.44 | 1 | $42 | $300,517 | 4 | $112 | $1,202,544 |
| Strategy11 | MNQ | 0.82 | 2 | $34 | $142,421 | 9 | $111 | $643,368 |
| Strategy45 | MES | 0.99 | 8 | $23 | $82,875 | 51 | $109 | $526,214 |
| AutoStrategy101 | MNQ | 0.80 | 3 | $31 | $135,080 | 14 | $106 | $631,616 |
| AutoStrategy33 | MES | 0.73 | 5 | $27 | $131,303 | 26 | $106 | $682,206 |
| Strategy60 | MNQ | 1.11 | 2 | $40 | $122,829 | 7 | $102 | $431,026 |
| Strategy61a | MES | 0.53 | 21 | $16 | $106,891 | 150+ | $86 | $753,087 |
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
| Strategy105TheCat | MNQ | 0.33 | 23 | $28 | $291,940 | 49 | $32 | $461,943 |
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
| keyed 4 Enhanced | MES | 0.35 | 2 | $4 | $37,844 | 9 | $13 | $170,493 |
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
| Strategy50f1 | MES | 0.33 | 1 | $1 | $6,501 | 4 | $2 | $25,976 |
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
| Strategy50f1 | MNQ | 0.03 | 1 | $0 | $13,094 | 1 | $0 | $13,094 |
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

The sizes of the two rules above are set by what the cost model lets each class trade, so a few classes with several contracts at once and long holding times (Strategy25 above all) make up most of the risk. Here every class-market of NQ and ES gets the same limit instead: the largest tested size (the sizes the cost model was run at; a size in between could be a little larger) whose daily standard deviation does not exceed a cap (no position where one contract exceeds it) and which keeps at least two thirds of the one-contract Sharpe ratio (orders sent at once) or 90% of it with no more than a tenth of the exits late (orders worked over 1, 3 or 10 minutes inside the model's volume limits, as in the section below). The cap is raised until the book's capital (daily standard deviation / 0.5%) reaches 10, 25, 50 and 100 million dollars. Of class-markets of one market whose daily results have a correlation of 0.9 or more only the one with the highest Sharpe ratio is held. **Settings and the screens in the first column use the whole history or the same years: these are in-sample figures, and the section after this one says what to expect instead.**

| Class-markets | Orders | Capital aimed at | Cap: daily sd of one position | Positions (contracts NQ, ES) | Capital at 0.5% a day | Net a day | a year, % of that capital | Sharpe | Before 2024: net a day (Sharpe) | Since 2024: net a day (Sharpe) | Largest drawdown, % of the capital |
|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|
| all that pay at one contract (282) | sent at once | 10 million | $1,907 | 212 (NQ 173, ES 276) | $10.2 million | $8,437 | 20.9% | 2.64 | $4,043 (1.60) | $16,079 (3.94) | 5.5% |
| all that pay at one contract (282) | sent at once | 25 million | $3,725 | 257 (NQ 328, ES 475) | $28.9 million | $20,983 | 18.3% | 2.30 | $9,789 (1.46) | $40,448 (3.34) | 5.9% |
| all that pay at one contract (282) | sent at once | 50 million | $5,821 | 270 (NQ 469, ES 655) | $50.6 million | $32,909 | 16.4% | 2.07 | $14,624 (1.27) | $64,705 (3.02) | 6.4% |
| all that pay at one contract (282) | sent at once | 100 million | $14,211 | 278 (NQ 901, ES 1117) | $116.3 million | $67,627 | 14.7% | 1.85 | $29,126 (1.07) | $134,576 (2.77) | 7.2% |
| all that pay at one contract (220) | worked over 1 minute | 10 million | $2,384 | 189 (NQ 103, ES 172) | $13.1 million | $8,484 | 16.3% | 2.05 | $3,731 (1.29) | $16,738 (2.97) | 6.4% |
| all that pay at one contract (220) | worked over 1 minute | 25 million | $5,821 | 216 (NQ 133, ES 236) | $25.8 million | $14,884 | 14.6% | 1.83 | $6,391 (1.13) | $29,634 (2.67) | 6.2% |
| all that pay at one contract (220) | worked over 1 minute | 50 million: not reached | $22,204 | 220 (NQ 134, ES 265) | $32.5 million | $16,926 | 13.1% | 1.65 | $7,673 (1.03) | $32,993 (2.40) | 6.5% |
| all that pay at one contract (245) | worked over 3 minutes | 10 million | $2,384 | 206 (NQ 157, ES 321) | $14.5 million | $10,777 | 18.7% | 2.35 | $5,015 (1.49) | $20,782 (3.41) | 6.7% |
| all that pay at one contract (245) | worked over 3 minutes | 25 million | $3,725 | 228 (NQ 216, ES 427) | $26.2 million | $18,192 | 17.5% | 2.21 | $8,276 (1.40) | $35,413 (3.19) | 5.4% |
| all that pay at one contract (245) | worked over 3 minutes | 50 million | $9,095 | 242 (NQ 284, ES 729) | $56.5 million | $33,277 | 14.8% | 1.87 | $15,427 (1.20) | $64,276 (2.69) | 6.3% |
| all that pay at one contract (245) | worked over 3 minutes | 100 million: not reached | $54,210 | 245 (NQ 289, ES 1011) | $89.7 million | $45,904 | 12.9% | 1.62 | $21,556 (1.03) | $88,186 (2.35) | 6.4% |
| all that pay at one contract (252) | worked over 10 minutes | 10 million | $2,384 | 210 (NQ 199, ES 365) | $14.6 million | $11,374 | 19.6% | 2.47 | $5,316 (1.56) | $21,894 (3.60) | 7.3% |
| all that pay at one contract (252) | worked over 10 minutes | 25 million | $3,725 | 232 (NQ 293, ES 479) | $26.5 million | $19,870 | 18.9% | 2.38 | $9,159 (1.50) | $38,470 (3.46) | 5.9% |
| all that pay at one contract (252) | worked over 10 minutes | 50 million | $7,276 | 245 (NQ 434, ES 781) | $55.6 million | $37,099 | 16.8% | 2.12 | $17,687 (1.40) | $70,811 (3.01) | 6.6% |
| all that pay at one contract (252) | worked over 10 minutes | 100 million | $17,764 | 251 (NQ 574, ES 1103) | $109.6 million | $64,783 | 14.9% | 1.88 | $31,823 (1.27) | $122,019 (2.63) | 6.9% |
| walk-forward score above zero (158) | sent at once | 10 million | $2,980 | 132 (NQ 152, ES 204) | $12.8 million | $9,414 | 18.6% | 2.34 | $4,881 (1.70) | $17,297 (3.18) | 4.5% |
| walk-forward score above zero (158) | sent at once | 25 million | $4,657 | 149 (NQ 244, ES 283) | $26.1 million | $17,374 | 16.8% | 2.12 | $8,715 (1.51) | $32,433 (2.90) | 4.3% |
| walk-forward score above zero (158) | sent at once | 50 million | $9,095 | 153 (NQ 412, ES 452) | $51.1 million | $31,288 | 15.4% | 1.94 | $15,080 (1.33) | $59,473 (2.71) | 4.9% |
| walk-forward score above zero (158) | sent at once | 100 million | $22,204 | 158 (NQ 725, ES 822) | $111.6 million | $61,507 | 13.9% | 1.75 | $30,180 (1.20) | $115,981 (2.43) | 5.7% |
| walk-forward score above zero (121) | worked over 1 minute | 10 million | $3,725 | 114 (NQ 81, ES 95) | $12.9 million | $7,820 | 15.3% | 1.93 | $3,499 (1.30) | $15,323 (2.71) | 4.7% |
| walk-forward score above zero (121) | worked over 1 minute | 25 million: not reached | $9,095 | 120 (NQ 88, ES 106) | $17.7 million | $9,780 | 13.9% | 1.75 | $4,196 (1.09) | $19,476 (2.53) | 5.8% |
| walk-forward score above zero (138) | worked over 3 minutes | 10 million | $2,980 | 119 (NQ 112, ES 216) | $12.1 million | $8,685 | 18.1% | 2.28 | $4,033 (1.56) | $16,763 (3.18) | 3.9% |
| walk-forward score above zero (138) | worked over 3 minutes | 25 million | $5,821 | 134 (NQ 174, ES 310) | $27.4 million | $17,325 | 15.9% | 2.01 | $7,913 (1.37) | $33,671 (2.80) | 3.9% |
| walk-forward score above zero (138) | worked over 3 minutes | 50 million | $22,204 | 138 (NQ 200, ES 571) | $52.2 million | $28,400 | 13.7% | 1.73 | $13,136 (1.12) | $54,907 (2.46) | 5.3% |
| walk-forward score above zero (138) | worked over 3 minutes | 100 million: not reached | $34,694 | 138 (NQ 200, ES 590) | $56.2 million | $29,204 | 13.1% | 1.65 | $13,232 (1.02) | $56,940 (2.40) | 5.7% |
| walk-forward score above zero (143) | worked over 10 minutes | 10 million | $2,980 | 122 (NQ 129, ES 239) | $12.4 million | $9,160 | 18.6% | 2.34 | $4,394 (1.63) | $17,436 (3.24) | 4.0% |
| walk-forward score above zero (143) | worked over 10 minutes | 25 million | $5,821 | 137 (NQ 223, ES 360) | $29.6 million | $19,436 | 16.5% | 2.09 | $9,250 (1.48) | $37,125 (2.86) | 4.2% |
| walk-forward score above zero (143) | worked over 10 minutes | 50 million | $11,369 | 142 (NQ 320, ES 577) | $56.2 million | $34,333 | 15.4% | 1.94 | $17,584 (1.45) | $63,419 (2.59) | 4.9% |
| walk-forward score above zero (143) | worked over 10 minutes | 100 million | $43,368 | 143 (NQ 384, ES 871) | $103.5 million | $56,522 | 13.8% | 1.73 | $26,997 (1.21) | $107,794 (2.39) | 5.7% |
| walk-forward score of at least 0.3 (71) | sent at once | 10 million | $4,657 | 68 (NQ 131, ES 123) | $13.0 million | $9,455 | 18.3% | 2.31 | $6,047 (2.03) | $15,380 (2.80) | 5.8% |
| walk-forward score of at least 0.3 (71) | sent at once | 25 million | $9,095 | 69 (NQ 233, ES 198) | $25.9 million | $17,067 | 16.6% | 2.09 | $10,716 (1.76) | $28,111 (2.59) | 5.9% |
| walk-forward score of at least 0.3 (71) | sent at once | 50 million | $22,204 | 71 (NQ 416, ES 328) | $56.5 million | $33,128 | 14.8% | 1.86 | $20,960 (1.59) | $54,287 (2.29) | 6.4% |
| walk-forward score of at least 0.3 (71) | sent at once | 100 million | $67,763 | 71 (NQ 718, ES 502) | $102.3 million | $56,424 | 13.9% | 1.75 | $36,595 (1.53) | $90,904 (2.12) | 6.4% |
| walk-forward score of at least 0.3 (51) | worked over 1 minute | 10 million: not reached | $4,657 | 50 (NQ 44, ES 26) | $7.4 million | $4,523 | 15.4% | 1.93 | $2,624 (1.62) | $7,819 (2.43) | 6.1% |
| walk-forward score of at least 0.3 (61) | worked over 3 minutes | 10 million | $4,657 | 59 (NQ 84, ES 130) | $10.5 million | $7,366 | 17.6% | 2.22 | $4,326 (1.88) | $12,644 (2.77) | 5.7% |
| walk-forward score of at least 0.3 (61) | worked over 3 minutes | 25 million: not reached | $34,694 | 61 (NQ 108, ES 207) | $24.5 million | $14,951 | 15.4% | 1.93 | $8,772 (1.47) | $25,681 (2.55) | 5.5% |
| walk-forward score of at least 0.3 (64) | worked over 10 minutes | 10 million | $4,657 | 61 (NQ 101, ES 157) | $11.5 million | $8,427 | 18.5% | 2.33 | $5,182 (2.05) | $14,063 (2.85) | 5.3% |
| walk-forward score of at least 0.3 (64) | worked over 10 minutes | 25 million | $11,369 | 63 (NQ 171, ES 308) | $25.8 million | $17,406 | 17.0% | 2.15 | $11,067 (1.94) | $28,413 (2.56) | 5.5% |
| walk-forward score of at least 0.3 (64) | worked over 10 minutes | 50 million | $54,210 | 64 (NQ 209, ES 408) | $50.2 million | $29,987 | 15.1% | 1.90 | $17,896 (1.52) | $50,984 (2.43) | 5.0% |
| walk-forward score of at least 0.3 (64) | worked over 10 minutes | 100 million: not reached | $67,763 | 64 (NQ 210, ES 418) | $53.2 million | $30,925 | 14.6% | 1.85 | $18,490 (1.46) | $52,520 (2.38) | 5.3% |
| strongest evidence (22) | sent at once | 10 million | $9,095 | 20 (NQ 61, ES 36) | $11.8 million | $6,351 | 13.6% | 1.71 | $3,095 (1.20) | $12,013 (2.35) | 5.4% |
| strongest evidence (22) | sent at once | 25 million | $22,204 | 22 (NQ 131, ES 61) | $30.1 million | $14,642 | 12.2% | 1.54 | $7,630 (1.15) | $26,835 (2.06) | 6.4% |
| strongest evidence (22) | sent at once | 50 million | $54,210 | 22 (NQ 219, ES 124) | $55.2 million | $26,123 | 11.9% | 1.50 | $14,375 (1.17) | $46,551 (1.96) | 6.5% |
| strongest evidence (22) | sent at once | 100 million | $165,436 | 22 (NQ 348, ES 332) | $114.5 million | $49,749 | 10.9% | 1.38 | $27,969 (1.03) | $87,621 (1.84) | 8.5% |
| strongest evidence (16) | worked over 1 minute | 10 million: not reached | $3,725 | 14 (NQ 13, ES 9) | $3.2 million | $1,643 | 13.0% | 1.63 | $909 (1.36) | $2,918 (2.07) | 8.8% |
| strongest evidence (21) | worked over 3 minutes | 10 million | $22,204 | 21 (NQ 39, ES 49) | $13.3 million | $7,004 | 13.3% | 1.67 | $4,374 (1.39) | $11,570 (2.08) | 5.3% |
| strongest evidence (21) | worked over 3 minutes | 25 million: not reached | $34,694 | 21 (NQ 39, ES 50) | $14.8 million | $7,505 | 12.7% | 1.61 | $4,629 (1.29) | $12,499 (2.05) | 6.2% |
| strongest evidence (22) | worked over 10 minutes | 10 million | $9,095 | 20 (NQ 50, ES 47) | $10.6 million | $5,935 | 14.1% | 1.78 | $3,472 (1.51) | $10,212 (2.22) | 6.4% |
| strongest evidence (22) | worked over 10 minutes | 25 million | $34,694 | 22 (NQ 79, ES 94) | $26.4 million | $14,103 | 13.5% | 1.70 | $8,574 (1.43) | $23,704 (2.11) | 5.8% |
| strongest evidence (22) | worked over 10 minutes | 50 million: not reached | $67,763 | 22 (NQ 81, ES 115) | $33.9 million | $17,324 | 12.9% | 1.62 | $11,120 (1.39) | $28,098 (1.99) | 5.9% |

"Walk-forward score" is that of the class's first search on that market (README); "strongest evidence" is the README's list. A position of one contract is an integer step: at small caps many classes are left out because one contract is already above the cap; the micros (one tenth) fill that gap, at the micros' own costs.

## What settings chosen from earlier years earned in later ones

Everything above and below uses settings chosen on the same history. This section does not (what hindsight is left in it is said below; the class-markets themselves are those in the book today, which was decided with the whole history in view): for every class the search of its first grid was repeated a year at a time, settings chosen from the earlier years of NQ and ES and read in the
following year (2021 to 2026-11-13; optimizer runs with Standard fills and approximate costs). Each class-market's daily result is divided by the market's average daily range, so that every one counts the same in every year, and the series
are added up with equal weights, one contract of each, no sizes. The author's set-ups, the set each first search ranked first with the whole history in view, and the delivered versions are read on the same days (381 of the 399 series have test dates, 378 of the 391 of the delivered versions; most start in 2021, two in 2022, four in 2024); the last two are in sample.
The delivered versions are their final runs (one-minute fills where NinjaTrader allows them, full modeled costs); for many class-markets they are another set than the first search's. The classes came into this folder in the order of an earlier
back-test's Sharpe ratio after publication, which flatters the author's set-ups (and, less, the walk-forward) of the first classes delivered.

| Classes | Market | Class-markets | Walk-forward: Sharpe ratio of the book (mean of the single ones) | The author's set-ups, where they are a set of the grid | First search's set of the whole history (in sample, optimizer's runs) | Delivered versions (in sample, final runs) | Walk-forward book by year |
|---|---|---:|---:|---:|---:|---:|---|
| author's classes | NQ | 180 | **−0.49** (0.07) | −1.34 (−0.05; 175 class-markets) | 0.64 (0.45) | 0.69 (0.32; 178 class-markets) | 2021 −0.41, 2022 −1.96, 2023 0.64, 2024 −0.17, 2025 −0.32, 2026 −0.68 |
| author's classes | ES | 181 | **−1.51** (−0.26) | −2.16 (−0.56; 176 class-markets) | −0.17 (0.13) | 0.07 (0.08; 175 class-markets) | 2021 −1.64, 2022 −2.52, 2023 −0.74, 2024 −1.18, 2025 −1.50, 2026 −1.58 |
| author's classes | NQ and ES | 361 | **−1.08** (−0.10) | −1.89 (−0.31; 351 class-markets) | 0.23 (0.29) | 0.38 (0.20; 353 class-markets) | 2021 −1.13, 2022 −2.32, 2023 −0.11, 2024 −0.76, 2025 −0.98, 2026 −1.21 |
| all versions in the book | NQ | 199 | **−0.43** (0.05) | −1.36 (−0.11; 193 class-markets) | 0.70 (0.43) | 0.76 (0.30; 197 class-markets) | 2021 −0.47, 2022 −1.79, 2023 0.70, 2024 −0.13, 2025 −0.24, 2026 −0.64 |
| all versions in the book | ES | 200 | **−1.53** (−0.30) | −2.30 (−0.67; 194 class-markets) | −0.15 (0.08) | 0.08 (0.05; 194 class-markets) | 2021 −1.74, 2022 −2.46, 2023 −0.81, 2024 −1.24, 2025 −1.39, 2026 −1.62 |
| all versions in the book | NQ and ES | 399 | **−1.06** (−0.13) | −1.98 (−0.39; 387 class-markets) | 0.27 (0.26) | 0.42 (0.17; 391 class-markets) | 2021 −1.21, 2022 −2.20, 2023 −0.12, 2024 −0.77, 2025 −0.88, 2026 −1.21 |

**Side by side.** The author's settings and the optimized ones of a class take partly different trades (mean correlation of their daily results in the walk-forward: NQ 0.31, ES 0.31). With every series scaled to the same risk, half of it in each, the walk-forward book of the author's classes has a Sharpe ratio of 0.07 on NQ (0.47 the walk-forward sets alone, −0.40 the author's set-ups alone); −2.98 on ES (−1.57 the walk-forward sets alone, −4.33 the author's set-ups alone). Half of each is better than the author's set-ups and worse than the walk-forward sets alone, on both markets: running both versions side by side lowers the risk-adjusted return (whether their orders come at other minutes was not measured). (The scaling uses each series' standard deviation of the whole period, so it is a comparison, not a rule one could have followed.)

**Choosing the classes as well.** Taken over every class with equal weights the walk-forward earns nothing. That is a statement about the sum, not about every class. Do the classes that did well in their own walk-forward years go on doing well? Each year from 2023 on, the class-markets are held whose walk-forward Sharpe ratio of the earlier years (2021 on) reaches a threshold, all with the same risk (the standard deviation of 2021), and read in that year. Of 399 class-markets 348, 347, 348, 348 take part in 2023, 2024, 2025 and 2026. Left out, each year by the days before it: class-markets whose optimizer run beat the final run of the same settings by 1.0 of Sharpe ratio or more (fill artifacts; 2023: LivermoreStrategy ES, LivermoreStrategy NQ, Strategy106 ES, Strategy106 NQ, Strategy3v2 ES, Strategy3v2 NQ, keyed 133 ES, keyed 133 NQ; 2024 also Strategy108v2_B_Enhanced NQ), and 43 whose risk in 2021 is below a hundredth of the market's daily range (targets of a few ticks, or no trade at all, as 67min12 and 67min14 to 17 on ES). What is left of hindsight in it: the fill comparison uses the set the first search chose with the whole history in view (394 class-markets, 293 with one-minute fills and 101 whose class allows Standard fills only; the sets of the yearly choices have no such run); the optimizer's approximate costs use each set's fill hours and stop share of its whole run; and the thresholds were looked at side by side. With the screen taken over the whole period, as this page did until 2026-12-01 08:16 (an independent review found it), the figures differ by at most 0.02 (at least 1.0, NQ and ES: 1.28 both ways); without the screen for fills (the floor on the 2021 risk stays) that row would read 4.77, made by fill artifacts. The ranks of the early (2021 and 2022) and of the later Sharpe ratios (2023 on) have a correlation of 0.27 on NQ and 0.34 on ES (175 and 173 class-markets), so the good ones persist to a degree.

| Market | Held when the earlier walk-forward Sharpe ratio is | Class-markets held in 2023, 2024, 2025, 2026 | Sharpe ratio of the book 2023 to 2026-11-13 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---:|---:|---:|---:|---:|
| NQ | anything (all) | 175, 174, 175, 175 | **0.10** | 0.94 | 0.17 | −0.26 | −0.58 |
| NQ | at least 0.0 | 89, 92, 92, 93 | **0.46** | 0.87 | 0.77 | 0.53 | −0.36 |
| NQ | at least 0.3 | 56, 58, 58, 56 | **0.59** | 0.89 | 0.88 | 0.99 | −0.54 |
| NQ | at least 0.5 | 44, 39, 42, 37 | **0.60** | 0.61 | 1.13 | 1.01 | −0.37 |
| NQ | at least 1.0 | 16, 13, 11, 6 | **1.38** | 1.99 | 1.40 | 1.07 | 1.12 |
| ES | anything (all) | 173, 173, 173, 173 | **−1.68** | −1.62 | −1.67 | −1.36 | −2.10 |
| ES | at least 0.0 | 64, 61, 64, 64 | **−0.55** | −0.81 | −0.81 | −0.10 | −0.47 |
| ES | at least 0.3 | 39, 29, 28, 24 | **−0.47** | −0.30 | −1.28 | −0.20 | −0.14 |
| ES | at least 0.5 | 23, 22, 15, 9 | **0.20** | 0.06 | 0.28 | −0.17 | 0.75 |
| ES | at least 1.0 | 7, 3, 2, 2 | **0.58** | 0.13 | 1.30 | −0.28 | 4.33 |
| NQ and ES | anything (all) | 348, 347, 348, 348 | **−0.86** | −0.39 | −0.85 | −0.86 | −1.41 |
| NQ and ES | at least 0.0 | 153, 153, 156, 157 | **0.05** | 0.18 | 0.15 | 0.28 | −0.43 |
| NQ and ES | at least 0.3 | 95, 87, 86, 80 | **0.24** | 0.44 | 0.21 | 0.66 | −0.48 |
| NQ and ES | at least 0.5 | 67, 61, 57, 46 | **0.50** | 0.46 | 0.94 | 0.76 | −0.17 |
| NQ and ES | at least 1.0 | 23, 16, 13, 8 | **1.28** | 1.20 | 1.67 | 0.98 | 1.41 |

Read with the same caution: optimizer runs, approximate costs, Standard fills, one path of four years, few class-markets at the highest thresholds (two on ES in 2025 and 2026). On NQ a choice by earlier years has earned a Sharpe ratio between about 0.5 and 1.4; on ES it has lost at the lower thresholds and earned 0.20 and 0.58 at the two highest, on 9 to 23 and on 2 to 7 class-markets. These are the figures to have in mind when reading the in-sample books of this page.

What the same rule would hold next (walk-forward Sharpe ratio over all its years, 2021 to 2026-11-13, in brackets; the year 2027 is the test it has not had): at least 1.0 on NQ: `Strategy69` (1.23), `Strategy57` (1.15), `Strategy63g` (1.08), `Strategy25` (1.04), `Strategy6_B_Enhanced` (1.00), `AutoStrategy78` (1.00); on ES: `Strategy63g` (1.29). At least 0.5 and below 1.0 on NQ: `Strategy94v3` (0.95), `Strategy45` (0.85), `keyed 115` (0.84), `AutoStrategy77` (0.82), `Strategy3` (0.80), `Strategy9_Enhanced` (0.80), `Strategy83b` (0.72), `AutoStrategy79` (0.71), `Strategy6` (0.68), `keyed 1 Enhanced` (0.66), `Strategy5` (0.66), `Strategy94` (0.66), `Strategy49` (0.65), `Strategy61d` (0.64), `Strategy13` (0.63), `Strategy1` (0.60), `Strategy40` (0.59), `Strategy14` (0.57), `Strategy28` (0.53), `AutoStrategy55` (0.52), `keyed 3 Enhanced (July)` (0.52), `Manus` (0.52), `AutoStrategy101` (0.51), `AIStrategy6ShortandLong` (0.51); on ES: `Strategy63d` (0.98), `Strategy25` (0.94), `AutoStrategy77` (0.82), `Strategy57` (0.81), `Strategy61b` (0.66), `CHAuthorityVWAP_Simple_Fixed` (0.51). "keyed" is the replica of a keyed build (folder `optimized`). The walk-forward is that of the first search's settings, which the delivered candidate need not be.

The step from the first search's in-sample column to the walk-forward is the price of choosing with the whole history in view; the delivered column differs in costs, fills and population too (for the 155 class-markets whose delivered settings are the first search's set the combined Sharpe ratio is 0.28 in the optimizer's runs and 0.22 in the final runs). On ES the walk-forward book loses, so the ES (and MES) figures of this folder rest on the in-sample choice far more than the NQ figures do.

## More contracts without larger orders

A class can run on neighbouring bar periods side by side, each chart with a part of the contracts. Test inside the first grids of 12 classes of this folder, walk-forward (settings chosen from the earlier years of NQ and ES, read in the following year; optimizer runs, approximate costs; range-normalized Sharpe ratio, mean over classes and over NQ and ES): the chosen set alone 0.30, the chosen set on its own and on the two neighbouring bar periods of the grid, a third of the contracts each (a half at the edge of a grid), 0.31; the chosen set and all its neighbours 0.26; five different neighbourhoods 0.27; all bar periods of the grid 0.21. Spreading over the two neighbouring bar periods costs no risk-adjusted return in this test (a set at the edge of its grid has one neighbour only, so two charts); spreading further does cost some. The test reads daily results: that the orders then come at other minutes was not measured, and it takes a contract for every chart.

## With every order inside the model's volume limits

The tables above send each order at once. Here every order of the delivered versions is *worked*: released a minute at a time, never more than the model's limits allow (0.75% of a minute's volume on NQ and 1% on ES for an
order sent at once, 3% and 5% for one worked through the minute). What has not filled of an entry after the schedule's minutes is canceled; an exit continues until the position is flat and counts as late when it
is not finished in time. The sizes are the steps of a fixed ladder, taken from the smallest on up to the one with the most net result a day, and the ladder ends at the first step with more than a tenth of the exits late or that the model cannot price; of these each position takes the last step before the first one that keeps less than 90% (two thirds) of its
one-contract Sharpe ratio in the same replay, or the one with the most net result a day (so a position that loses at one contract and pays at a larger size can be held). A fill that waits is priced at the average of its minute's open, high, low and close; an order small enough to go at once, a resting target and a stop in its own minute keep the recorded price; what a target leaves unfilled goes at the minute's open. The classes have no setting that does this: the replay shows what an execution program that slices
orders could carry, in the model, on the same history the settings were chosen on. Every entry is worked as a market order, also that of a class that enters with resting limit orders; the volume limits count the orders of one class on one side,
not those of other classes; a strategy's own deadline (Strategy253's announcement) is not known to the replay; days run to 2026-11-16, when the last orders settle. NQ and ES only (no ledgers were made for the micros), delivered versions of the author's classes and of the keyed replicas.

| Orders worked over | Each position at the size that | Positions given a size above zero | Net a day | Sharpe | Since 2024: net a day, Sharpe | Largest drawdown | Capital at 0.5% a day | Share of $50 million |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 minute | keeps 90% of the one-contract Sharpe ratio | 233 of 393 | $16,996 | 1.66 | $33,121, 2.41 | $2,138,805 | $32.56 million | 65% |
| 1 minute | keeps two thirds of it | 233 of 393 | $21,078 | 1.49 | $42,900, 2.31 | $3,192,409 | $44.82 million | 90% |
| 1 minute | has the most net profit a day | 235 of 393 | $22,239 | 1.25 | $48,777, 2.10 | $4,200,196 | $56.36 million | 113% |
| 3 minutes | keeps 90% of the one-contract Sharpe ratio | 252 of 393 | $46,351 | 1.61 | $89,605, 2.34 | $5,636,152 | $91.13 million | 182% |
| 3 minutes | keeps two thirds of it | 252 of 393 | $62,214 | 1.42 | $124,170, 2.18 | $10,084,435 | $138.73 million | 277% |
| 3 minutes | has the most net profit a day | 254 of 393 | $65,504 | 1.23 | $143,489, 2.07 | $13,373,537 | $169.35 million | 339% |
| 10 minutes | keeps 90% of the one-contract Sharpe ratio | 258 of 393 | $95,280 | 1.66 | $175,469, 2.32 | $10,495,812 | $182.18 million | 364% |
| 10 minutes | keeps two thirds of it | 258 of 393 | $126,362 | 1.43 | $244,575, 2.10 | $20,299,082 | $280.73 million | 561% |
| 10 minutes | has the most net profit a day | 262 of 393 | $132,339 | 1.28 | $271,620, 1.99 | $26,278,933 | $328.40 million | 657% |

Per position, orders worked over 10 minutes (net result a day, the Sharpe ratio in brackets):

| Strategy | Market | Version | One contract | Last size with exits on time | Keeps 90% of the Sharpe | Keeps two thirds | Most net a day |
|---|---|---|---|---|---:|---:|---:|
| AutoStrategy83 | ES | `s2` | $171 (0.68; 0.0% late) | 30 (40: 16.6% late) | 30: $4,808 (0.66) | 30: $4,808 (0.66) | 30: $4,808 (0.66) |
| Strategy61b | ES | `s1` | $69 (1.11; 0.3% late) | 50 (75: 21.7% late) | 50: $3,171 (1.06) | 50: $3,171 (1.06) | 50: $3,171 (1.06) |
| AIStrategy9LongandShort | ES | `s2` | $98 (0.85; 0.2% late) | 50 (75: 20.8% late) | 8: $715 (0.78) | 50: $3,080 (0.59) | 50: $3,080 (0.59) |
| Strategy46 | ES | `s1` | $37 (0.56; 0.0% late) | 100 (end of the ladder) | 100: $2,504 (0.76) | 100: $2,504 (0.76) | 100: $2,504 (0.76) |
| AutoStrategy77 | ES | `s1` | $81 (1.29; 0.2% late) | 50 (75: 15.8% late) | 30: $2,056 (1.17) | 50: $2,482 (1.00) | 50: $2,482 (1.00) |
| AutoStrategy | ES | `s1b` | $67 (0.76; 0.0% late) | 50 (75: 21.6% late) | 25: $1,509 (0.70) | 50: $2,400 (0.59) | 50: $2,400 (0.59) |
| Strategy25 | NQ | `s2` | $798 (0.62; 2.1% late) | 3 (4: 12.5% late) | 3: $2,312 (0.61) | 3: $2,312 (0.61) | 3: $2,312 (0.61) |
| Strategy3_D_Enhanced | NQ | `s1h` | $204 (0.86; 0.0% late) | 100 (end of the ladder) | 4: $746 (0.79) | 12: $1,656 (0.59) | 20: $2,163 (0.47) |
| Strategy46e | ES | `s1` | $29 (0.44; 0.0% late) | 100 (end of the ladder) | 100: $2,042 (0.62) | 100: $2,042 (0.62) | 100: $2,042 (0.62) |
| Strategy42 | ES | `s1b` | $55 (0.84; 0.0% late) | 50 (75: 28.1% late) | 30: $1,407 (0.77) | 50: $2,031 (0.71) | 50: $2,031 (0.71) |
| Strategy3_B_Enhanced | ES | `s1b` | $78 (0.60; 0.0% late) | 50 (75: 20.5% late) | 4: $282 (0.55) | 25: $1,302 (0.40) | 50: $1,988 (0.31) |
| Strategy25 | ES | `s2` | $498 (0.70; 0.2% late) | 4 (5 not priced) | 4: $1,974 (0.69) | 4: $1,974 (0.69) | 4: $1,974 (0.69) |
| Strategy40 | ES | `s2` | $47 (0.72; 0.0% late) | 50 (75: 10.2% late) | 40: $1,570 (0.65) | 50: $1,921 (0.64) | 50: $1,921 (0.64) |
| Strategy6 | ES | `s1b` | $72 (0.53; 0.0% late) | 50 (75: 18.0% late) | 10: $678 (0.50) | 40: $1,803 (0.37) | 50: $1,905 (0.33) |
| keyed 120a (June) | ES | `s1b` | $67 (0.64; 0.0% late) | 40 (50: 10.9% late) | 25: $1,475 (0.59) | 40: $1,884 (0.48) | 40: $1,884 (0.48) |
| AutoStrategy55 | ES | `s1` | $47 (0.65; 0.0% late) | 100 (end of the ladder) | 100: $1,883 (0.64) | 100: $1,883 (0.64) | 100: $1,883 (0.64) |
| AutoStrategy33 | ES | `s1` | $47 (0.61; 0.1% late) | 50 (75: 17.9% late) | 50: $1,813 (0.56) | 50: $1,813 (0.56) | 50: $1,813 (0.56) |
| Strategy15c_Enhanced | ES | `s2` | $39 (0.79; 0.0% late) | 50 (75: 25.1% late) | 50: $1,789 (0.71) | 50: $1,789 (0.71) | 50: $1,789 (0.71) |
| Strategy66a | ES | `s2` | $51 (0.86; 0.0% late) | 50 (75: 17.8% late) | 12: $547 (0.78) | 50: $1,648 (0.66) | 50: $1,648 (0.66) |
| Strategy45 | ES | `s2` | $36 (1.10; 0.0% late) | 50 (75: 25.8% late) | 50: $1,610 (1.07) | 50: $1,610 (1.07) | 50: $1,610 (1.07) |
| AutoStrategy83 | NQ | `s2` | $332 (0.93; 0.7% late) | 5 (6: 10.6% late) | 5: $1,606 (0.91) | 5: $1,606 (0.91) | 5: $1,606 (0.91) |
| keyed 115 | NQ | `s1c` | $149 (1.03; 0.3% late) | 75 (100: 19.8% late) | 2: $281 (0.98) | 8: $832 (0.74) | 30: $1,587 (0.38) |
| AutoStrategy94 | ES | `s1b` | $188 (0.35; 0.0% late) | 10 (12: 11.8% late) | 6: $1,013 (0.32) | 10: $1,566 (0.30) | 10: $1,566 (0.30) |
| Strategy26 | ES | `s1b` | $46 (0.62; 0.0% late) | 50 (75: 19.8% late) | 8: $340 (0.58) | 50: $1,524 (0.49) | 50: $1,524 (0.49) |
| Strategy9_Enhanced | ES | `s1b` | $48 (0.64; 0.0% late) | 50 (75: 30.8% late) | 6: $263 (0.58) | 30: $1,024 (0.46) | 50: $1,497 (0.40) |
| AutoStrategy76 | ES | `s1` | $54 (0.55; 0.1% late) | 30 (40: 10.8% late) | 30: $1,432 (0.53) | 30: $1,432 (0.53) | 30: $1,432 (0.53) |
| Strategy13 | ES | `s2` | $46 (0.35; 0.1% late) | 50 (75: 18.3% late) | 6: $257 (0.33) | 50: $1,414 (0.24) | 50: $1,414 (0.24) |
| AIStrategy9LongandShort | NQ | `s2` | $191 (0.92; 1.0% late) | 8 (10: 16.4% late) | 8: $1,372 (0.85) | 8: $1,372 (0.85) | 8: $1,372 (0.85) |
| Strategy39_Enhanced | ES | `s1` | $52 (0.69; 0.0% late) | 25 (30: 12.7% late) | 25: $1,356 (0.70) | 25: $1,356 (0.70) | 25: $1,356 (0.70) |
| Strategy43 | ES | `s2` | $30 (0.33; 0.2% late) | 50 (75: 24.4% late) | 50: $1,314 (0.33) | 50: $1,314 (0.33) | 50: $1,314 (0.33) |
| Strategy3_B_Enhanced | NQ | `s1b` | $222 (0.93; 0.5% late) | 6 (8: 13.3% late) | 6: $1,271 (0.88) | 6: $1,271 (0.88) | 6: $1,271 (0.88) |
| Strategy11 | ES | `s1` | $36 (0.32; 0.0% late) | 50 (75: 20.4% late) | 1: $36 (0.32) | 50: $1,214 (0.24) | 50: $1,214 (0.24) |
| AutoStrategy81 | ES | `s1` | $108 (0.41; 0.1% late) | 15 (20: 10.1% late) | 5: $489 (0.37) | 15: $1,205 (0.31) | 15: $1,205 (0.31) |
| Strategy9 | ES | `s1` | $42 (0.42; 0.0% late) | 50 (75: 19.7% late) | 2: $78 (0.39) | 50: $1,185 (0.29) | 50: $1,185 (0.29) |
| Strategy29 | ES | `s2` | $29 (0.29; 0.0% late) | 50 (75: 24.6% late) | 20: $563 (0.29) | 50: $1,182 (0.25) | 50: $1,182 (0.25) |
| Strategy28 | ES | `s2` | $33 (0.35; 0.1% late) | 50 (75: 22.0% late) | 10: $298 (0.32) | 50: $1,172 (0.28) | 50: $1,172 (0.28) |
| AutoStrategy90 | ES | `s1b` | $144 (0.32; 0.0% late) | 12 (15: 10.9% late) | 3: $401 (0.30) | 10: $1,028 (0.23) | 12: $1,130 (0.21) |
| Strategy51 | ES | `s1b` | $30 (0.78; 0.0% late) | 50 (75: 18.6% late) | 12: $320 (0.71) | 50: $1,094 (0.68) | 50: $1,094 (0.68) |
| Strategy43 | NQ | `s2` | $186 (1.12; 0.2% late) | 6 (8: 16.8% late) | 6: $1,089 (1.13) | 6: $1,089 (1.13) | 6: $1,089 (1.13) |
| Strategy77c_B_Enhanced | ES | `s1` | $21 (0.53; 0.0% late) | 50 (75: 11.4% late) | 50: $1,072 (0.54) | 50: $1,072 (0.54) | 50: $1,072 (0.54) |
| Strategy60 | NQ | `s2` | $198 (1.07; 2.2% late) | 6 (8: 12.9% late) | 6: $1,056 (0.97) | 6: $1,056 (0.97) | 6: $1,056 (0.97) |
| Strategy14 | NQ | `s1` | $194 (0.91; 0.6% late) | 6 (8: 12.8% late) | 6: $1,053 (0.85) | 6: $1,053 (0.85) | 6: $1,053 (0.85) |
| Strategy31 | NQ | `s1b` | $171 (0.91; 1.9% late) | 6 (8: 13.0% late) | 6: $1,035 (0.96) | 6: $1,035 (0.96) | 6: $1,035 (0.96) |
| Strategy60 | ES | `s2` | $73 (0.70; 0.1% late) | 30 (40: 10.2% late) | 6: $396 (0.64) | 15: $786 (0.51) | 30: $1,023 (0.34) |
| Strategy3 | NQ | `s1b` | $194 (0.72; 1.9% late) | 6 (8 not priced) | 3: $524 (0.66) | 6: $1,000 (0.65) | 6: $1,000 (0.65) |
| AutoStrategy77 | NQ | `s1` | $136 (1.16; 1.1% late) | 8 (10: 17.3% late) | 8: $968 (1.11) | 8: $968 (1.11) | 8: $968 (1.11) |
| Strategy42_A_Enhanced | ES | `s2` | $22 (0.80; 0.0% late) | 50 (75: 34.9% late) | 30: $601 (0.74) | 50: $947 (0.70) | 50: $947 (0.70) |
| Strategy9_Enhanced | NQ | `s1b` | $162 (1.25; 0.5% late) | 6 (8: 17.3% late) | 6: $946 (1.22) | 6: $946 (1.22) | 6: $946 (1.22) |
| Strategy39 | ES | `s1` | $40 (0.53; 0.0% late) | 25 (30: 12.5% late) | 25: $936 (0.48) | 25: $936 (0.48) | 25: $936 (0.48) |
| keyed 159 | NQ | `s2c` | $56 (0.74; 0.0% late) | 75 (100: 16.9% late) | 10: $460 (0.67) | 20: $718 (0.52) | 40: $887 (0.32) |
| Strategy732023to2024v3 | ES | `s1` | $300 (0.31; 1.5% late) | 3 (4: 15.9% late) | 3: $883 (0.32) | 3: $883 (0.32) | 3: $883 (0.32) |
| Strategy6 | NQ | `s1b` | $179 (0.69; 0.8% late) | 6 (8: 13.7% late) | 3: $483 (0.63) | 6: $869 (0.59) | 6: $869 (0.59) |
| Strategy11 | NQ | `s1` | $160 (0.74; 0.5% late) | 6 (8: 14.1% late) | 6: $848 (0.67) | 6: $848 (0.67) | 6: $848 (0.67) |
| Strategy13 | NQ | `s2` | $156 (0.68; 0.5% late) | 6 (8: 12.8% late) | 6: $841 (0.63) | 6: $841 (0.63) | 6: $841 (0.63) |
| AutoStrategy78 | ES | `s2` | $74 (0.71; 0.1% late) | 40 (50: 11.9% late) | 5: $337 (0.64) | 15: $759 (0.50) | 20: $829 (0.41) |
| Strategy50c1 | ES | `s2` | $21 (0.56; 0.5% late) | 40 (50: 12.3% late) | 40: $811 (0.53) | 40: $811 (0.53) | 40: $811 (0.53) |
| Strategy40 | NQ | `s2` | $90 (0.94; 0.9% late) | 10 (12: 10.0% late) | 10: $810 (0.87) | 10: $810 (0.87) | 10: $810 (0.87) |
| Strategy61b | NQ | `s1` | $125 (1.09; 0.3% late) | 6 (8: 11.8% late) | 6: $770 (1.13) | 6: $770 (1.13) | 6: $770 (1.13) |
| Strategy95 | NQ | `s1` | $100 (0.94; 1.8% late) | 8 (10: 16.0% late) | 8: $758 (0.92) | 8: $758 (0.92) | 8: $758 (0.92) |
| Strategy30 | ES | `s2` | $27 (0.44; 0.3% late) | 50 (75: 24.3% late) | 20: $488 (0.41) | 40: $707 (0.33) | 50: $749 (0.29) |
| Strategy40rev | ES | `s1` | $95 (0.74; 0.0% late) | 8 (10 not priced) | 8: $746 (0.73) | 8: $746 (0.73) | 8: $746 (0.73) |
| AutoStrategy92 | NQ | `s1` | $389 (0.60; 1.1% late) | 2 (3: 18.7% late) | 2: $733 (0.57) | 2: $733 (0.57) | 2: $733 (0.57) |
| Strategy1 | NQ | `s1` | $133 (0.75; 0.6% late) | 6 (8: 14.0% late) | 6: $712 (0.70) | 6: $712 (0.70) | 6: $712 (0.70) |
| keyed 134 | NQ | `s1c` | $40 (0.58; 0.2% late) | 100 (end of the ladder) | 8: $284 (0.54) | 20: $539 (0.41) | 40: $703 (0.27) |
| AutoStrategy88 | ES | `s1` | $59 (0.49; 0.0% late) | 25 (30: 11.8% late) | 3: $158 (0.44) | 10: $390 (0.33) | 25: $703 (0.24) |
| Strategy7202122 | ES | `s2` | $62 (0.53; 0.0% late) | 50 (75: 20.5% late) | 3: $169 (0.49) | 12: $488 (0.36) | 25: $659 (0.24) |
| Strategy32 | NQ | author's settings | $84 (0.87; 0.6% late) | 8 (10: 13.7% late) | 8: $639 (0.86) | 8: $639 (0.86) | 8: $639 (0.86) |
| Strategy40rev | NQ | `s1` | $160 (0.68; 3.7% late) | 4 (5: 11.0% late) | 4: $632 (0.70) | 4: $632 (0.70) | 4: $632 (0.70) |
| Strategy3_D_Enhanced | ES | `s1h` | $64 (0.51; 0.0% late) | 100 (end of the ladder) | 4: $237 (0.47) | 12: $511 (0.34) | 20: $626 (0.25) |
| keyed 120a Enhanced (July) | ES | `s1` | $24 (0.26; 0.0% late) | 50 (75 not priced) | 15: $343 (0.24) | 30: $534 (0.19) | 50: $625 (0.13) |
| Strategy29 | NQ | `s2` | $119 (0.61; 1.1% late) | 6 (8: 16.3% late) | 4: $437 (0.57) | 6: $617 (0.54) | 6: $617 (0.54) |
| Strategy8 | NQ | `s1` | $163 (0.57; 0.3% late) | 8 (10: 11.6% late) | 2: $304 (0.54) | 5: $527 (0.38) | 8: $588 (0.27) |
| AutoStrategy55 | NQ | `s1` | $67 (0.53; 0.0% late) | 10 (12: 10.7% late) | 10: $584 (0.54) | 10: $584 (0.54) | 10: $584 (0.54) |
| Strategy50a1 | ES | `s1` | $23 (0.45; 0.0% late) | 50 (75: 20.1% late) | 6: $125 (0.41) | 30: $465 (0.32) | 50: $572 (0.24) |
| keyed 120a (June) | NQ | `s1b` | $126 (0.66; 0.9% late) | 5 (6: 10.7% late) | 5: $570 (0.62) | 5: $570 (0.62) | 5: $570 (0.62) |
| keyed 115 | ES | `s1c` | $59 (0.81; 0.0% late) | 100 (end of the ladder) | 2: $109 (0.74) | 6: $246 (0.56) | 25: $533 (0.29) |
| Strategy61a | ES | author's settings | $12 (0.84; 0.0% late) | 50 (75: 12.8% late) | 50: $531 (0.80) | 50: $531 (0.80) | 50: $531 (0.80) |
| Strategy1_Enhanced | ES | `s1` | $25 (0.33; 0.1% late) | 50 (75: 26.1% late) | 8: $177 (0.30) | 20: $348 (0.24) | 50: $521 (0.14) |
| Strategy47 | ES | `s1b` | $17 (0.99; 0.3% late) | 40 (50: 11.8% late) | 30: $414 (0.90) | 40: $520 (0.85) | 40: $520 (0.85) |
| Strategy66a | NQ | `s2` | $86 (0.88; 0.5% late) | 6 (8: 13.4% late) | 6: $508 (0.90) | 6: $508 (0.90) | 6: $508 (0.90) |
| Strategy66b | ES | `s1` | $14 (0.38; 0.0% late) | 50 (75: 14.3% late) | 6: $75 (0.34) | 50: $499 (0.30) | 50: $499 (0.30) |
| Strategy28 | NQ | `s2` | $85 (0.50; 0.8% late) | 6 (8: 13.1% late) | 6: $493 (0.49) | 6: $493 (0.49) | 6: $493 (0.49) |
| Strategy39_Enhanced | NQ | `s1` | $52 (0.45; 0.0% late) | 8 (10: 13.0% late) | 8: $489 (0.56) | 8: $489 (0.56) | 8: $489 (0.56) |
| Strategy83b | ES | `s1b` | $14 (0.42; 0.6% late) | 50 (75: 32.7% late) | 3: $37 (0.38) | 50: $478 (0.30) | 50: $478 (0.30) |
| Strategy49_A_Enhanced | NQ | `s1h` | $28 (0.78; 0.0% late) | 20 (25: 14.8% late) | 4: $99 (0.70) | 20: $473 (0.66) | 20: $473 (0.66) |
| Strategy8 | ES | `s1` | $71 (0.45; 0.0% late) | 50 (75: 11.4% late) | 2: $130 (0.41) | 6: $285 (0.30) | 15: $472 (0.20) |
| Strategy1_Enhanced | NQ | `s1` | $83 (0.66; 0.6% late) | 6 (8: 13.3% late) | 6: $465 (0.63) | 6: $465 (0.63) | 6: $465 (0.63) |
| keyed 210B | NQ | `s2` | $99 (0.61; 0.6% late) | 6 (8: 12.8% late) | 3: $273 (0.56) | 6: $461 (0.47) | 6: $461 (0.47) |
| AutoStrategy81 | NQ | `s1` | $242 (0.58; 1.1% late) | 2 (3: 12.1% late) | 2: $458 (0.55) | 2: $458 (0.55) | 2: $458 (0.55) |
| Strategy50c1 | NQ | `s2` | $44 (0.69; 1.4% late) | 10 (12: 12.0% late) | 10: $455 (0.71) | 10: $455 (0.71) | 10: $455 (0.71) |
| Strategy3_C_Enhanced | NQ | `s1b` | $116 (0.69; 0.3% late) | 75 (100: 13.1% late) | 1: $116 (0.69) | 5: $392 (0.47) | 8: $451 (0.34) |
| CHAuthorityVWAP_Simple_Fixed | NQ | `s2a` | $60 (1.00; 0.6% late) | 8 (10: 14.8% late) | 8: $449 (0.96) | 8: $449 (0.96) | 8: $449 (0.96) |
| keyed 210A | NQ | `s2` | $93 (0.74; 0.6% late) | 6 (8: 13.7% late) | 3: $259 (0.70) | 6: $441 (0.60) | 6: $441 (0.60) |
| Strategy2 | NQ | `s1b` | $101 (0.89; 0.9% late) | 5 (6: 10.1% late) | 4: $352 (0.80) | 5: $436 (0.80) | 5: $436 (0.80) |
| Strategy50d | ES | `s2` | $15 (0.61; 0.0% late) | 30 (40: 10.6% late) | 30: $432 (0.59) | 30: $432 (0.59) | 30: $432 (0.59) |
| Strategy63c | ES | `s1b` | $9 (0.66; 0.0% late) | 50 (75: 18.2% late) | 50: $432 (0.62) | 50: $432 (0.62) | 50: $432 (0.62) |
| Strategy46c | ES | `s1` | $14 (1.02; 0.0% late) | 100 (end of the ladder) | 100: $427 (1.01) | 100: $427 (1.01) | 100: $427 (1.01) |
| AutoStrategy90 | NQ | `s1b` | $237 (0.45; 2.0% late) | 2 (3: 23.5% late) | 1: $237 (0.45) | 2: $425 (0.41) | 2: $425 (0.41) |
| AutoStrategy | NQ | `s1b` | $101 (0.67; 0.6% late) | 5 (6: 11.0% late) | 2: $191 (0.63) | 5: $420 (0.56) | 5: $420 (0.56) |
| Strategy12 | NQ | `s2` | $105 (0.40; 1.5% late) | 6 (8: 12.3% late) | 3: $305 (0.39) | 6: $419 (0.28) | 6: $419 (0.28) |
| AIStrategy6ShortandLong | NQ | `s1b` | $85 (0.60; 0.4% late) | 8 (10: 10.0% late) | 4: $298 (0.56) | 8: $417 (0.41) | 8: $417 (0.41) |
| Strategy3_A_Enhanced | NQ | `s1h` | $67 (0.55; 0.3% late) | 50 (75: 10.8% late) | 4: $242 (0.50) | 8: $356 (0.37) | 15: $406 (0.23) |
| Strategy26 | NQ | `s1b` | $90 (0.70; 0.9% late) | 6 (8: 14.2% late) | 3: $243 (0.64) | 6: $404 (0.54) | 6: $404 (0.54) |
| Strategy46 | NQ | `s1` | $77 (0.82; 0.6% late) | 6 (8: 10.6% late) | 6: $402 (0.84) | 6: $402 (0.84) | 6: $402 (0.84) |
| AutoStrategy33 | NQ | `s1` | $72 (0.50; 0.1% late) | 6 (8: 16.4% late) | 6: $397 (0.48) | 6: $397 (0.48) | 6: $397 (0.48) |
| keyed 120a Enhanced (July) | NQ | `s1` | $66 (0.39; 0.6% late) | 6 (8: 15.7% late) | 6: $394 (0.39) | 6: $394 (0.39) | 6: $394 (0.39) |
| AutoStrategy93 | NQ | `s1` | $132 (1.17; 1.0% late) | 3 (4: 13.1% late) | 3: $379 (1.13) | 3: $379 (1.13) | 3: $379 (1.13) |
| Strategy30 | NQ | `s2` | $80 (0.69; 1.7% late) | 5 (6: 12.1% late) | 5: $378 (0.67) | 5: $378 (0.67) | 5: $378 (0.67) |
| Strategy3_C_Enhanced | ES | `s1b` | $62 (0.67; 0.0% late) | 100 (end of the ladder) | 3: $170 (0.62) | 6: $269 (0.50) | 15: $368 (0.27) |
| Strategy6_B_Enhanced | NQ | `s1h` | $89 (0.67; 0.9% late) | 5 (6: 10.7% late) | 3: $241 (0.61) | 5: $359 (0.55) | 5: $359 (0.55) |
| keyed 1 Enhanced | NQ | author's settings | $61 (0.68; 0.2% late) | 6 (8: 15.3% late) | 6: $358 (0.67) | 6: $358 (0.67) | 6: $358 (0.67) |
| Strategy50 | ES | `s1b` | $22 (0.40; 0.2% late) | 50 (75: 22.3% late) | 5: $98 (0.36) | 20: $292 (0.27) | 50: $358 (0.14) |
| Strategy106_A_Enhanced | NQ | `s1b` | $66 (0.36; 0.0% late) | 75 (100: 22.5% late) | 2: $118 (0.33) | 6: $278 (0.26) | 10: $357 (0.20) |
| Strategy41a | ES | `s1` | $23 (0.34; 0.0% late) | 25 (30: 10.0% late) | 15: $346 (0.35) | 15: $346 (0.35) | 15: $346 (0.35) |
| AutoStrategy78 | NQ | `s2` | $112 (0.75; 0.2% late) | 4 (5: 10.7% late) | 2: $207 (0.70) | 4: $343 (0.60) | 4: $343 (0.60) |
| Strategy83b | NQ | `s1b` | $58 (1.07; 0.0% late) | 6 (8: 15.6% late) | 6: $328 (1.04) | 6: $328 (1.04) | 6: $328 (1.04) |
| Strategy51 | NQ | `s1b` | $47 (0.63; 1.3% late) | 6 (8: 12.7% late) | 6: $321 (0.79) | 6: $321 (0.79) | 6: $321 (0.79) |
| Strategy56 | ES | `s2` | $40 (0.74; 0.0% late) | 10 (12: 12.5% late) | 3: $111 (0.68) | 10: $320 (0.59) | 10: $320 (0.59) |
| Strategy32 | ES | author's settings | $10 (0.18; 0.0% late) | 50 (75: 13.8% late) | 10: $95 (0.18) | 50: $318 (0.12) | 50: $318 (0.12) |
| Strategy41a | NQ | `s1` | $61 (0.61; 0.0% late) | 5 (6 not priced) | 5: $311 (0.63) | 5: $311 (0.63) | 5: $311 (0.63) |
| AutoStrategy79 | NQ | `s2` | $39 (0.52; 0.0% late) | 8 (10: 19.0% late) | 8: $311 (0.52) | 8: $311 (0.52) | 8: $311 (0.52) |
| Strategy84filter | NQ | `s2` | $82 (0.83; 4.3% late) | 4 (5: 11.8% late) | 4: $306 (0.82) | 4: $306 (0.82) | 4: $306 (0.82) |
| Strategy52aRevised | NQ | `s1` | $43 (0.74; 1.9% late) | 8 (10: 11.8% late) | 6: $234 (0.67) | 8: $303 (0.65) | 8: $303 (0.65) |
| AutoStrategy88 | NQ | `s1` | $115 (0.54; 1.5% late) | 3 (4: 13.9% late) | 2: $213 (0.52) | 3: $279 (0.47) | 3: $279 (0.47) |
| Strategy46e | NQ | `s1` | $51 (0.54; 0.6% late) | 6 (8: 12.1% late) | 6: $278 (0.61) | 6: $278 (0.61) | 6: $278 (0.61) |
| Strategy94v3 | ES | `s1` | $50 (0.75; 1.0% late) | 6 (8: 12.0% late) | 6: $274 (0.68) | 6: $274 (0.68) | 6: $274 (0.68) |
| Strategy3_A_Enhanced | ES | `s1h` | $37 (0.53; 0.0% late) | 100 (end of the ladder) | 2: $69 (0.50) | 8: $198 (0.36) | 25: $273 (0.16) |
| Strategy14 | ES | `s1` | $12 (0.10; 0.0% late) | 50 (75: 19.1% late) | 3: $34 (0.10) | 6: $49 (0.07) | 40: $272 (0.06) |
| Strategy77c_B_Enhanced | NQ | `s1` | $37 (0.52; 0.0% late) | 8 (10: 17.6% late) | 8: $263 (0.46) | 8: $263 (0.46) | 8: $263 (0.46) |
| Strategy49 | ES | `s2` | $21 (0.47; 0.2% late) | 12 (15: 12.3% late) | 12: $262 (0.50) | 12: $262 (0.50) | 12: $262 (0.50) |
| Strategy44_Enhanced | NQ | `s1` | $59 (0.95; 0.4% late) | 5 (6: 10.5% late) | 4: $215 (0.87) | 5: $261 (0.85) | 5: $261 (0.85) |
| AutoStrategy98 | ES | `s1b` | $24 (0.70; 0.0% late) | 12 (15: 13.9% late) | 12: $261 (0.64) | 12: $261 (0.64) | 12: $261 (0.64) |
| Strategy50 | NQ | `s1b` | $48 (0.46; 0.7% late) | 6 (8: 12.7% late) | 6: $259 (0.44) | 6: $259 (0.44) | 6: $259 (0.44) |
| Strategy50a1 | NQ | `s1` | $46 (0.48; 1.4% late) | 6 (8: 13.3% late) | 6: $257 (0.45) | 6: $257 (0.45) | 6: $257 (0.45) |
| Strategy62 | NQ | `s1b` | $49 (0.49; 1.5% late) | 6 (8: 14.6% late) | 5: $228 (0.46) | 6: $256 (0.44) | 6: $256 (0.44) |
| Strategy5 | NQ | `s1` | $36 (0.56; 0.6% late) | 8 (10: 16.5% late) | 3: $101 (0.52) | 8: $248 (0.48) | 8: $248 (0.48) |
| Strategy24 | NQ | `s1` | $96 (0.62; 0.6% late) | 3 (4 not priced) | 2: $176 (0.58) | 3: $247 (0.54) | 3: $247 (0.54) |
| AutoStrategy92 | ES | `s1` | $73 (0.15; 0.0% late) | 5 (6 not priced) | 2: $134 (0.14) | 5: $247 (0.10) | 5: $247 (0.10) |
| Strategy60a | NQ | `s1b` | $74 (0.50; 3.8% late) | 5 (6 not priced) | 2: $139 (0.48) | 5: $246 (0.34) | 5: $246 (0.34) |
| Strategy9 | NQ | `s1` | $90 (0.49; 1.3% late) | 6 (8: 12.7% late) | 1: $90 (0.49) | 3: $188 (0.36) | 6: $245 (0.24) |
| Strategy69a | ES | `s1` | $15 (0.53; 0.2% late) | 25 (30: 12.8% late) | 5: $69 (0.48) | 20: $201 (0.36) | 25: $242 (0.35) |
| Strategy66b | NQ | `s1` | $48 (0.83; 0.5% late) | 6 (8: 16.3% late) | 5: $210 (0.76) | 6: $240 (0.74) | 6: $240 (0.74) |
| Strategy52aRevised | ES | `s1` | $14 (0.53; 0.0% late) | 30 (40: 12.1% late) | 5: $63 (0.48) | 20: $192 (0.37) | 30: $237 (0.31) |
| keyed 4 Enhanced | NQ | `s1` | $40 (0.41; 0.0% late) | 6 (8: 14.0% late) | 6: $217 (0.38) | 6: $217 (0.38) | 6: $217 (0.38) |
| CHAuthorityVWAP_Simple_Fixed | ES | `s2a` | $10 (0.32; 0.2% late) | 30 (40: 10.2% late) | 12: $107 (0.30) | 30: $214 (0.24) | 30: $214 (0.24) |
| Strategy14_B_Enhanced | NQ | `s1h` | $13 (0.34; 0.0% late) | 100 (end of the ladder) | 10: $124 (0.33) | 25: $214 (0.27) | 25: $214 (0.27) |
| Strategy49 | NQ | `s2` | $70 (0.84; 1.2% late) | 3 (4: 13.3% late) | 3: $206 (0.82) | 3: $206 (0.82) | 3: $206 (0.82) |
| Strategy39 | NQ | `s1` | $37 (0.31; 0.5% late) | 8 (10: 12.4% late) | 2: $71 (0.30) | 8: $200 (0.22) | 8: $200 (0.22) |
| AutoStrategy79 | ES | `s2` | $28 (0.32; 0.0% late) | 8 (10 not priced) | 5: $124 (0.29) | 8: $187 (0.27) | 8: $187 (0.27) |
| AutoStrategy98 | NQ | `s1b` | $63 (0.96; 0.5% late) | 3 (4: 14.6% late) | 3: $184 (0.95) | 3: $184 (0.95) | 3: $184 (0.95) |
| Strategy61d | NQ | `s1` | $28 (0.54; 0.6% late) | 8 (10: 10.9% late) | 4: $104 (0.51) | 8: $181 (0.45) | 8: $181 (0.45) |
| Strategy77c_A_Enhanced | ES | `s1b` | $6 (0.14; 0.0% late) | 50 (75: 29.4% late) | 1: $6 (0.14) | 20: $76 (0.09) | 50: $180 (0.09) |
| AutoStrategy101 | ES | `s1` | $29 (0.38; 0.0% late) | 8 (10: 12.0% late) | 2: $55 (0.36) | 8: $178 (0.30) | 8: $178 (0.30) |
| Strategy42 | NQ | `s1b` | $38 (0.32; 0.4% late) | 5 (6: 10.1% late) | 5: $178 (0.31) | 5: $178 (0.31) | 5: $178 (0.31) |
| Strategy7202122 | NQ | `s2` | $74 (0.35; 1.2% late) | 6 (8: 14.3% late) | 2: $137 (0.33) | 3: $156 (0.25) | 4: $169 (0.21) |
| Strategy24 | ES | `s1` | $58 (0.76; 0.0% late) | 3 (4 not priced) | 3: $169 (0.74) | 3: $169 (0.74) | 3: $169 (0.74) |
| AutoStrategy93 | ES | `s1` | $59 (1.02; 0.0% late) | 3 (4 not priced) | 3: $168 (0.96) | 3: $168 (0.96) | 3: $168 (0.96) |
| Strategy84filter | ES | `s2` | $20 (0.38; 0.0% late) | 15 (20: 10.8% late) | 4: $74 (0.35) | 10: $136 (0.26) | 15: $167 (0.21) |
| Strategy50d | NQ | `s2` | $29 (0.62; 2.1% late) | 6 (8: 10.3% late) | 6: $164 (0.58) | 6: $164 (0.58) | 6: $164 (0.58) |
| Strategy15c_Enhanced | NQ | `s2` | $27 (0.31; 1.3% late) | 6 (8: 16.1% late) | 6: $162 (0.31) | 6: $162 (0.31) | 6: $162 (0.31) |
| Strategy56 | NQ | `s2` | $53 (0.59; 0.3% late) | 3 (4: 12.5% late) | 3: $162 (0.62) | 3: $162 (0.62) | 3: $162 (0.62) |
| Strategy42_A_Enhanced | NQ | `s2` | $28 (0.51; 0.8% late) | 6 (8: 17.6% late) | 6: $161 (0.48) | 6: $161 (0.48) | 6: $161 (0.48) |
| Strategy77c_A_Enhanced | NQ | `s1b` | $25 (0.30; 1.3% late) | 6 (8: 15.3% late) | 6: $160 (0.32) | 6: $160 (0.32) | 6: $160 (0.32) |
| Strategy50i | NQ | `s1` | $28 (0.65; 1.2% late) | 6 (8: 11.0% late) | 6: $155 (0.61) | 6: $155 (0.61) | 6: $155 (0.61) |
| Strategy50i | ES | `s1` | $6 (0.28; 0.0% late) | 50 (75: 19.5% late) | 15: $82 (0.25) | 30: $133 (0.20) | 50: $154 (0.14) |
| AutoStrategy76 | NQ | `s1` | $40 (0.25; 0.6% late) | 3 (4 not priced) | 3: $147 (0.30) | 3: $147 (0.30) | 3: $147 (0.30) |
| AutoStrategy72 | NQ | `s1` | $45 (0.40; 0.8% late) | 3 (4: 11.1% late) | 3: $135 (0.40) | 3: $135 (0.40) | 3: $135 (0.40) |
| Strategy3 | ES | `s1b` | $34 (0.23; 0.2% late) | 6 (8 not priced) | 2: $64 (0.22) | 5: $114 (0.15) | 6: $131 (0.15) |
| Strategy47_C_Enhanced | ES | `s2` | $7 (0.52; 0.3% late) | 30 (40: 12.0% late) | 10: $59 (0.48) | 25: $113 (0.37) | 30: $122 (0.33) |
| Strategy60a | ES | `s1b` | $22 (0.27; 0.2% late) | 5 (6 not priced) | 5: $121 (0.30) | 5: $121 (0.30) | 5: $121 (0.30) |
| Manus | NQ | `s1` | $30 (0.50; 0.6% late) | 5 (6: 10.0% late) | 3: $82 (0.46) | 5: $119 (0.41) | 5: $119 (0.41) |
| AutoStrategy67 | ES | `s1b` | $30 (0.40; 0.1% late) | 5 (6 not priced) | 3: $79 (0.36) | 5: $118 (0.33) | 5: $118 (0.33) |
| Strategy69 | NQ | `s1b` | $41 (0.96; 2.4% late) | 3 (4: 11.7% late) | 3: $114 (0.89) | 3: $114 (0.89) | 3: $114 (0.89) |
| keyed 2 Enhanced | NQ | `s1b` | $19 (0.99; 0.0% late) | 8 (10: 13.7% late) | 5: $82 (0.90) | 8: $112 (0.78) | 8: $112 (0.78) |
| Strategy63h | ES | author's settings | $4 (0.46; 0.0% late) | 30 (40: 14.7% late) | 30: $108 (0.46) | 30: $108 (0.46) | 30: $108 (0.46) |
| Strategy54_Enhanced | ES | `s1` | $5 (0.49; 0.0% late) | 50 (75: 19.0% late) | 10: $40 (0.44) | 25: $76 (0.33) | 50: $104 (0.23) |
| Strategy64c | ES | `s2` | $6 (0.30; 0.0% late) | 15 (20: 14.2% late) | 15: $102 (0.32) | 15: $102 (0.32) | 15: $102 (0.32) |
| keyed 1 Enhanced | ES | author's settings | $8 (0.15; 0.0% late) | 50 (75: 24.6% late) | 5: $39 (0.15) | 12: $69 (0.11) | 40: $98 (0.05) |
| Strategy95 | ES | `s1` | $32 (0.55; 0.0% late) | 3 (4 not priced) | 3: $98 (0.55) | 3: $98 (0.55) | 3: $98 (0.55) |
| Strategy49_A_Enhanced | ES | `s1h` | $3 (0.18; 0.0% late) | 75 (100: 21.3% late) | 2: $6 (0.16) | 40: $90 (0.12) | 50: $97 (0.11) |
| AutoStrategy101 | NQ | `s1` | $92 (0.70; 1.3% late) | 1 (2: 10.2% late) | 1: $92 (0.70) | 1: $92 (0.70) | 1: $92 (0.70) |
| Strategy54_Enhanced | NQ | `s1` | $8 (0.41; 0.0% late) | 15 (20: 21.9% late) | 10: $73 (0.41) | 15: $92 (0.34) | 15: $92 (0.34) |
| AutoStrategy67 | NQ | `s1b` | $48 (0.36; 0.8% late) | 2 (3: 10.8% late) | 2: $92 (0.35) | 2: $92 (0.35) | 2: $92 (0.35) |
| Claude37 | NQ | `s2` | $30 (0.46; 0.0% late) | 3 (4 not priced) | 3: $88 (0.45) | 3: $88 (0.45) | 3: $88 (0.45) |
| Strategy23 | NQ | `s1b` | $17 (0.40; 0.5% late) | 6 (8: 13.6% late) | 6: $88 (0.38) | 6: $88 (0.38) | 6: $88 (0.38) |
| Strategy59 | NQ | `s1b` | $20 (0.24; 0.2% late) | 6 (8: 15.5% late) | 1: $20 (0.24) | 6: $87 (0.19) | 6: $87 (0.19) |
| Strategy45 | NQ | `s2` | $16 (0.22; 0.0% late) | 5 (6: 10.8% late) | 5: $85 (0.23) | 5: $85 (0.23) | 5: $85 (0.23) |
| Strategy63c | NQ | `s1b` | $11 (0.39; 0.0% late) | 8 (10: 11.0% late) | 8: $82 (0.38) | 8: $82 (0.38) | 8: $82 (0.38) |
| Strategy79 | NQ | `s1` | $38 (0.14; 5.5% late) | 3 (4: 10.5% late) | 1: $38 (0.14) | 3: $82 (0.10) | 3: $82 (0.10) |
| Strategy57 | ES | `s2` | $11 (0.41; 0.6% late) | 10 (12: 11.2% late) | 4: $38 (0.38) | 10: $79 (0.32) | 10: $79 (0.32) |
| Strategy64c | NQ | `s2` | $19 (0.46; 1.8% late) | 3 (4: 14.3% late) | 3: $66 (0.52) | 3: $66 (0.52) | 3: $66 (0.52) |
| Strategy108v2_A_Enhanced | NQ | `s1` | $4 (0.21; 0.0% late) | 12 (15: 11.1% late) | 10: $64 (0.33) | 10: $64 (0.33) | 10: $64 (0.33) |
| Strategy61a | NQ | author's settings | $9 (0.41; 3.7% late) | 6 (8: 11.1% late) | 6: $57 (0.43) | 6: $57 (0.43) | 6: $57 (0.43) |
| Strategy87 | NQ | author's settings | $15 (0.82; 1.7% late) | 4 (5: 10.3% late) | 4: $56 (0.78) | 4: $56 (0.78) | 4: $56 (0.78) |
| Strategy90 | ES | `s1` | $6 (0.20; 0.0% late) | 50 (75: 19.4% late) | 2: $12 (0.19) | 8: $37 (0.14) | 15: $56 (0.12) |
| Strategy46c | NQ | `s1` | $14 (0.74; 0.0% late) | 4 (5: 14.3% late) | 4: $53 (0.83) | 4: $53 (0.83) | 4: $53 (0.83) |
| Strategy57 | NQ | `s2` | $50 (0.92; 8.3% late) | 1 (2: 10.2% late) | 1: $50 (0.92) | 1: $50 (0.92) | 1: $50 (0.92) |
| Strategy2v2 | NQ | `s1b` | $17 (0.29; 0.0% late) | 3 (4: 11.0% late) | 3: $47 (0.27) | 3: $47 (0.27) | 3: $47 (0.27) |
| Strategy48 | NQ | `s1b` | $4 (0.15; 0.9% late) | 15 (20: 10.7% late) | 10: $39 (0.14) | 15: $45 (0.11) | 15: $45 (0.11) |
| Strategy14_B_Enhanced | ES | `s1h` | $5 (0.20; 0.0% late) | 100 (end of the ladder) | 4: $18 (0.19) | 10: $36 (0.15) | 20: $44 (0.09) |
| keyed 134 | ES | `s1c` | $12 (0.35; 0.0% late) | 100 (end of the ladder) | 2: $22 (0.33) | 4: $33 (0.25) | 6: $42 (0.22) |
| Strategy62a | ES | `s1` | $7 (0.70; 0.0% late) | 6 (8: 10.7% late) | 6: $41 (0.66) | 6: $41 (0.66) | 6: $41 (0.66) |
| Strategy50g1 | ES | `s2` | $3 (0.15; 0.0% late) | 30 (40: 12.9% late) | 2: $6 (0.14) | 10: $24 (0.11) | 30: $41 (0.06) |
| Strategy63g | ES | `s1` | $2 (0.30; 0.0% late) | 15 (20: 11.8% late) | 15: $41 (0.39) | 15: $41 (0.39) | 15: $41 (0.39) |
| Strategy53 | NQ | `s1b` | $15 (0.40; 1.0% late) | 3 (4: 10.6% late) | 2: $30 (0.41) | 3: $39 (0.35) | 3: $39 (0.35) |
| Strategy6_A_Enhanced | NQ | `s1b` | $9 (0.18; 0.4% late) | 5 (6: 10.0% late) | 4: $33 (0.17) | 5: $39 (0.16) | 5: $39 (0.16) |
| Strategy90 | NQ | `s1` | $14 (0.25; 0.0% late) | 6 (8: 12.8% late) | 2: $27 (0.24) | 4: $37 (0.17) | 4: $37 (0.17) |
| Strategy69a | NQ | `s1` | $17 (0.38; 3.5% late) | 3 (4: 10.0% late) | 2: $31 (0.34) | 3: $37 (0.28) | 3: $37 (0.28) |
| Strategy106_B_Enhanced | NQ | `s1` | $28 (0.27; 5.7% late) | 2 (3: 11.8% late) | 1: $28 (0.27) | 1: $28 (0.27) | 2: $31 (0.15) |
| Strategy10 | NQ | author's settings | $17 (0.11; 2.9% late) | 6 (8: 13.3% late) | 1: $17 (0.11) | 2: $28 (0.10) | 2: $28 (0.10) |
| Strategy63f | ES | `s1` | $1 (0.10; 0.0% late) | 20 (25: 14.6% late) | 20: $26 (0.24) | 20: $26 (0.24) | 20: $26 (0.24) |
| Strategy63g | NQ | `s1` | $4 (0.28; 0.0% late) | 5 (6: 13.9% late) | 5: $25 (0.34) | 5: $25 (0.34) | 5: $25 (0.34) |
| Claude37 | ES | `s2` | $8 (0.21; 0.0% late) | 3 (4 not priced) | 3: $25 (0.23) | 3: $25 (0.23) | 3: $25 (0.23) |
| Strategy82 | NQ | `s1` | $23 (0.47; 4.6% late) | 1 (2: 13.7% late) | 1: $23 (0.47) | 1: $23 (0.47) | 1: $23 (0.47) |
| Strategy48c | NQ | `s1b` | −$5 (-0.19; 1.6% late) | 20 (25 not priced) | none | none | 10: $23 (0.08) |
| Strategy63b | NQ | `s1` | $1 (0.15; 2.8% late) | 10 (12: 11.4% late) | 10: $22 (0.31) | 10: $22 (0.31) | 10: $22 (0.31) |
| Strategy41 | ES | `s2` | $6 (0.38; 0.0% late) | 3 (4: 14.9% late) | 3: $20 (0.42) | 3: $20 (0.42) | 3: $20 (0.42) |
| Strategy14_A_Enhanced | ES | `s1h` | $3 (0.23; 0.7% late) | 6 (8: 11.4% late) | 6: $19 (0.22) | 6: $19 (0.22) | 6: $19 (0.22) |
| Strategy42_B_Enhanced | ES | `s1h` | $1 (0.14; 0.5% late) | 15 (20: 10.1% late) | 15: $19 (0.17) | 15: $19 (0.17) | 15: $19 (0.17) |
| Strategy2 | ES | `s1b` | $7 (0.09; 0.1% late) | 50 (75: 20.3% late) | 1: $7 (0.09) | 4: $18 (0.06) | 4: $18 (0.06) |
| Strategy42_B_Enhanced | NQ | `s1h` | $6 (0.40; 2.7% late) | 3 (4: 10.4% late) | 3: $16 (0.39) | 3: $16 (0.39) | 3: $16 (0.39) |
| Strategy82 | ES | `s1` | $3 (0.15; 0.4% late) | 4 (5: 11.6% late) | 4: $16 (0.17) | 4: $16 (0.17) | 4: $16 (0.17) |
| Strategy2v2 | ES | `s1b` | $3 (0.09; 0.0% late) | 15 (20: 12.6% late) | 2: $5 (0.09) | 5: $10 (0.07) | 10: $15 (0.05) |
| Strategy47_C_Enhanced | NQ | `s2` | $3 (0.09; 0.7% late) | 6 (8: 12.7% late) | 1: $3 (0.09) | 1: $3 (0.09) | 6: $14 (0.08) |
| Strategy62a | NQ | `s1` | $7 (0.30; 0.6% late) | 2 (3: 10.9% late) | 2: $13 (0.29) | 2: $13 (0.29) | 2: $13 (0.29) |
| Strategy100 | NQ | `s1` | $13 (0.26; 0.5% late) | 8 (10 not priced) | 1: $13 (0.26) | 1: $13 (0.26) | 1: $13 (0.26) |
| Strategy63e | NQ | `s2` | $4 (0.47; 1.2% late) | 5 (6: 10.5% late) | 2: $8 (0.45) | 5: $13 (0.31) | 5: $13 (0.31) |
| Strategy41 | NQ | `s2` | $12 (0.38; 4.4% late) | 1 (2: 34.3% late) | 1: $12 (0.38) | 1: $12 (0.38) | 1: $12 (0.38) |
| Strategy87 | ES | author's settings | $3 (0.25; 0.0% late) | 25 (30: 12.1% late) | 3: $8 (0.24) | 4: $8 (0.20) | 15: $12 (0.08) |
| Strategy63d | NQ | `s1b` | $1 (0.23; 0.0% late) | 8 (10: 14.7% late) | 5: $11 (0.38) | 5: $11 (0.38) | 5: $11 (0.38) |
| Strategy63h | NQ | author's settings | $2 (0.74; 0.0% late) | 4 (5: 12.5% late) | 4: $8 (0.69) | 4: $8 (0.69) | 4: $8 (0.69) |
| CHAuthorityVWAP_Touch | NQ | `s1` | $3 (0.24; 0.0% late) | 100 (end of the ladder) | 1: $3 (0.24) | 3: $8 (0.20) | 3: $8 (0.20) |
| Strategy0_A_Enhanced | NQ | `s1` | $8 (0.58; 0.6% late) | 1 (2: 10.6% late) | 1: $8 (0.58) | 1: $8 (0.58) | 1: $8 (0.58) |
| AutoStrategy99_Enhanced | ES | `s1` | $1 (0.30; 0.0% late) | 40 (50: 17.1% late) | 3: $2 (0.29) | 6: $4 (0.22) | 25: $7 (0.10) |
| keyed 2 Enhanced | ES | `s1b` | $2 (0.22; 0.0% late) | 50 (75: 25.7% late) | 3: $7 (0.21) | 4: $7 (0.18) | 4: $7 (0.18) |
| AutoStrategy99_Enhanced | NQ | `s1` | $4 (0.46; 0.9% late) | 2 (3: 10.9% late) | 2: $7 (0.43) | 2: $7 (0.43) | 2: $7 (0.43) |
| Strategy5_A_Enhanced | NQ | `s1h` | $1 (0.04; 1.5% late) | 15 (20: 10.6% late) | 5: $7 (0.08) | 5: $7 (0.08) | 5: $7 (0.08) |
| Strategy69v2 | ES | `s1b` | $1 (0.28; 0.0% late) | 6 (8: 12.3% late) | 6: $7 (0.27) | 6: $7 (0.27) | 6: $7 (0.27) |
| Strategy105TheCat | ES | `s1` | $7 (0.15; 3.9% late) | 1 (2: 10.3% late) | 1: $7 (0.15) | 1: $7 (0.15) | 1: $7 (0.15) |
| Strategy50c1rev | ES | `s1b` | $2 (0.08; 0.0% late) | 30 (40: 13.7% late) | 4: $7 (0.09) | 4: $7 (0.09) | 4: $7 (0.09) |
| Strategy106_A_Enhanced | ES | `s1b` | $6 (0.06; 0.0% late) | 100 (end of the ladder) | 1: $6 (0.06) | 1: $6 (0.06) | 1: $6 (0.06) |
| Strategy50g1 | NQ | `s2` | $1 (0.02; 1.8% late) | 8 (10: 13.8% late) | 3: $5 (0.04) | 3: $5 (0.04) | 3: $5 (0.04) |
| AIStrategy6ShortandLong | ES | `s1b` | $5 (0.06; 0.0% late) | 5 (6 not priced) | 1: $5 (0.06) | 1: $5 (0.06) | 1: $5 (0.06) |
| Strategy0_A_Enhanced | ES | `s1` | $1 (0.14; 0.0% late) | 6 (8: 14.4% late) | 1: $1 (0.14) | 6: $5 (0.13) | 6: $5 (0.13) |
| Strategy50f1 | NQ | `s1` | $3 (0.07; 3.8% late) | 6 (8: 11.9% late) | 1: $3 (0.07) | 2: $4 (0.05) | 3: $5 (0.04) |
| Strategy63f | NQ | `s1` | $0 (0.05; 3.4% late) | 5 (6: 11.0% late) | 5: $5 (0.10) | 5: $5 (0.10) | 5: $5 (0.10) |
| Strategy63d | ES | `s1b` | $0 (0.04; 0.0% late) | 50 (75: 14.9% late) | 25: $4 (0.06) | 25: $4 (0.06) | 25: $4 (0.06) |
| AutoStrategy72 | ES | `s1` | $2 (0.04; 0.0% late) | 40 (50: 12.5% late) | 1: $2 (0.04) | 2: $4 (0.03) | 2: $4 (0.03) |
| Strategy31 | ES | `s1b` | −$0 (-0.00; 0.0% late) | 30 (40: 11.5% late) | none | none | 2: $4 (0.02) |
| keyed 101v2 | NQ | `s1` | $3 (0.28; 0.0% late) | 15 (20: 13.9% late) | 1: $3 (0.28) | 1: $3 (0.28) | 1: $3 (0.28) |
| AutoStrategy63 | NQ | author's settings | $3 (0.04; 2.3% late) | 6 (8: 11.7% late) | 1: $3 (0.04) | 1: $3 (0.04) | 1: $3 (0.04) |
| Strategy108v2_A_Enhanced | ES | `s1` | −$2 (-0.20; 0.0% late) | 50 (75: 10.4% late) | none | none | 10: $2 (0.02) |
| Strategy69 | ES | `s1b` | $2 (0.09; 0.2% late) | 1 (2 not priced) | 1: $2 (0.09) | 1: $2 (0.09) | 1: $2 (0.09) |
| Strategy63a | ES | `s1b` | $0 (0.05; 0.0% late) | 50 (75: 19.1% late) | 4: $1 (0.06) | 4: $1 (0.06) | 4: $1 (0.06) |
| Strategy47 | NQ | `s1b` | $1 (0.04; 1.1% late) | 6 (8: 10.7% late) | 1: $1 (0.04) | 1: $1 (0.04) | 1: $1 (0.04) |
| Strategy67min15 | NQ | `s1` | $1 (0.22; 4.7% late) | 1 (2: 11.7% late) | 1: $1 (0.22) | 1: $1 (0.22) | 1: $1 (0.22) |
| Strategy67min16 | NQ | `s1b` | $1 (0.22; 4.7% late) | 1 (2: 11.7% late) | 1: $1 (0.22) | 1: $1 (0.22) | 1: $1 (0.22) |
| Strategy67min17 | NQ | `s1` | $1 (0.22; 4.7% late) | 1 (2: 11.7% late) | 1: $1 (0.22) | 1: $1 (0.22) | 1: $1 (0.22) |
| Strategy50f1 | ES | `s1` | $1 (0.03; 0.0% late) | 15 (20: 11.4% late) | 1: $1 (0.03) | 1: $1 (0.03) | 1: $1 (0.03) |
| Strategy78c1unlocked | NQ | `s1` | $1 (0.05; 8.6% late) | 1 (2: 23.6% late) | 1: $1 (0.05) | 1: $1 (0.05) | 1: $1 (0.05) |
| Strategy63e | ES | `s2` | −$0 (-0.01; 0.6% late) | 20 (25: 11.0% late) | none | none | 4: $1 (0.03) |
| Strategy0 | ES | author's settings | $0 (0.03; 0.0% late) | 20 (25: 20.0% late) | 1: $0 (0.03) | 1: $0 (0.03) | 3: $0 (0.02) |
| AutoStrategy63 | ES | author's settings | −$8 (-0.13; 0.0% late) | 8 (10 not priced) | none | none | none |
| AutoStrategy94 | NQ | `s1b` | −$84 (-0.09; 2.4% late) | 2 (3: 19.4% late) | none | none | none |
| AutoStrategy97 | NQ | `s2` | not priced | none (1 not priced) | none | none | none |
| AutoStrategy97 | ES | `s2` | not priced | none (1 not priced) | none | none | none |
| Blockbaby2 | NQ | author's settings | −$8 (-0.41; 1.1% late) | 2 (3 not priced) | none | none | none |
| Blockbaby2 | ES | author's settings | −$10 (-1.46; 0.0% late) | 6 (8: 13.2% late) | none | none | none |
| CHAuthorityVWAP_Retest_v2 | NQ | `s1` | −$28 (-0.89; 1.9% late) | 12 (15: 11.2% late) | none | none | none |
| CHAuthorityVWAP_Retest_v2 | ES | `s1` | −$40 (-2.74; 0.1% late) | 50 (75: 12.8% late) | none | none | none |
| CHAuthorityVWAP_Touch | ES | `s1` | −$3 (-0.33; 0.0% late) | 100 (end of the ladder) | none | none | none |
| ContinuationStrategy | NQ | `s2` | −$39 (-0.33; 0.1% late) | 5 (6: 11.8% late) | none | none | none |
| ContinuationStrategy | ES | `s2` | not priced | none (1 not priced) | none | none | none |
| GROK3 | NQ | `s1` | −$4 (-0.44; 0.2% late) | 8 (10: 10.0% late) | none | none | none |
| GROK3 | ES | `s1` | −$6 (-1.12; 0.0% late) | 40 (50: 16.7% late) | none | none | none |
| LivermoreStrategy | NQ | author's settings | not priced | none (1 not priced) | none | none | none |
| LivermoreStrategy | ES | author's settings | not priced | none (1 not priced) | none | none | none |
| Manus | ES | `s1` | not priced | none (1 not priced) | none | none | none |
| OpenAI03 | NQ | author's settings | −$5 (-0.71; 0.0% late) | 8 (10: 17.3% late) | none | none | none |
| OpenAI03 | ES | author's settings | −$0 (-0.14; 0.0% late) | 50 (75: 20.0% late) | none | none | none |
| OpenAI04Reversed | NQ | `s2` | −$27 (-0.29; 0.2% late) | 8 (10: 16.5% late) | none | none | none |
| OpenAI04Reversed | ES | `s2` | −$17 (-0.30; 0.0% late) | 50 (75: 17.9% late) | none | none | none |
| Stddev | NQ | `s1` | −$6 (-0.31; 4.5% late) | 1 (2: 22.1% late) | none | none | none |
| Stddev | ES | `s1` | −$16 (-1.99; 0.1% late) | 3 (4: 10.5% late) | none | none | none |
| Strategy0_B_Enhanced | NQ | `s1` | −$1 (-0.10; 6.9% late) | 1 (2: 41.5% late) | none | none | none |
| Strategy0_B_Enhanced | ES | `s1` | −$3 (-1.04; 0.4% late) | 3 (4: 13.2% late) | none | none | none |
| Strategy1 | ES | `s1` | −$25 (-0.26; 0.1% late) | 8 (10 not priced) | none | none | none |
| Strategy10 | ES | author's settings | −$28 (-0.33; 0.1% late) | 25 (30: 11.6% late) | none | none | none |
| Strategy100 | ES | `s1` | −$27 (-1.05; 0.0% late) | 50 (75: 17.6% late) | none | none | none |
| Strategy101 | NQ | `s1b` | −$0 (-0.09; 0.0% late) | 10 (12: 10.5% late) | none | none | none |
| Strategy101 | ES | `s1b` | −$1 (-0.33; 0.0% late) | 50 (75: 16.2% late) | none | none | none |
| Strategy103TheDog | NQ | `s1` | not priced | none (1 not priced) | none | none | none |
| Strategy103TheDog | ES | `s1` | not priced | none (1 not priced) | none | none | none |
| Strategy104DualHMM | ES | author's settings | −$2 (-0.76; 0.0% late) | 10 (12: 10.3% late) | none | none | none |
| Strategy104_Enhanced | NQ | `s1b` | −$3 (-0.28; 1.3% late) | 15 (20: 10.1% late) | none | none | none |
| Strategy104_Enhanced | ES | `s1b` | −$3 (-0.96; 0.0% late) | 30 (40: 11.4% late) | none | none | none |
| Strategy105TheCat | NQ | `s1` | $34 (0.51; 24.0% late) | none (1: 24.0% late) | none | none | none |
| Strategy106 | NQ | `s1a` | not priced | none (1 not priced) | none | none | none |
| Strategy106 | ES | `s1a` | not priced | none (1 not priced) | none | none | none |
| Strategy106_B_Enhanced | ES | `s1` | −$78 (-1.37; 0.2% late) | 10 (12: 10.5% late) | none | none | none |
| Strategy108 | NQ | author's settings | −$283 (-1.92; 5.8% late) | 1 (2: 21.8% late) | none | none | none |
| Strategy108 | ES | author's settings | −$364 (-3.78; 0.1% late) | 6 (8: 14.0% late) | none | none | none |
| Strategy108v2_B_Enhanced | NQ | author's settings | −$6 (-0.40; 13.4% late) | none (1: 13.4% late) | none | none | none |
| Strategy108v2_B_Enhanced | ES | author's settings | −$2 (-0.14; 0.0% late) | 3 (4: 10.9% late) | none | none | none |
| Strategy12 | ES | `s2` | −$69 (-0.45; 0.0% late) | 50 (75: 17.2% late) | none | none | none |
| Strategy14_A_Enhanced | NQ | `s1h` | $11 (0.44; 32.4% late) | none (1: 32.4% late) | none | none | none |
| Strategy23 | ES | `s1b` | −$8 (-0.30; 0.0% late) | 50 (75: 28.0% late) | none | none | none |
| Strategy251 | NQ | `s1b` | −$2 (-0.12; 0.2% late) | 100 (end of the ladder) | none | none | none |
| Strategy251 | ES | `s1b` | −$5 (-0.53; 0.0% late) | 100 (end of the ladder) | none | none | none |
| Strategy252 | NQ | `s1` | −$4 (-0.18; 0.0% late) | 25 (30: 11.8% late) | none | none | none |
| Strategy252 | ES | `s1` | −$10 (-0.70; 0.0% late) | 100 (end of the ladder) | none | none | none |
| Strategy36 | NQ | `s1` | −$16 (-0.28; 0.6% late) | 6 (8: 11.5% late) | none | none | none |
| Strategy36 | ES | `s1` | −$2 (-0.05; 0.0% late) | 50 (75: 21.7% late) | none | none | none |
| Strategy3v2 | NQ | author's settings | −$2 (-0.18; 2.5% late) | 1 (2: 12.5% late) | none | none | none |
| Strategy3v2 | ES | author's settings | −$52 (-2.84; 0.1% late) | 10 (12: 14.9% late) | none | none | none |
| Strategy41_Enhanced | NQ | `s1h` | −$1 (-0.17; 5.9% late) | 1 (2: 17.0% late) | none | none | none |
| Strategy41_Enhanced | ES | `s1h` | −$2 (-0.27; 0.0% late) | 5 (6: 11.3% late) | none | none | none |
| Strategy44_Enhanced | ES | `s1` | not priced | none (1 not priced) | none | none | none |
| Strategy47_A_Enhanced | NQ | author's settings | −$1 (-0.35; 1.4% late) | 3 (4: 11.3% late) | none | none | none |
| Strategy47_A_Enhanced | ES | author's settings | −$2 (-0.50; 0.0% late) | 50 (75: 16.5% late) | none | none | none |
| Strategy47_B_Enhanced | NQ | author's settings | −$1 (-0.34; 0.0% late) | 6 (8: 12.5% late) | none | none | none |
| Strategy47_B_Enhanced | ES | author's settings | −$0 (-0.19; 0.0% late) | 40 (50: 14.3% late) | none | none | none |
| Strategy48 | ES | `s1b` | −$4 (-0.26; 0.0% late) | 75 (100: 11.4% late) | none | none | none |
| Strategy48a | NQ | `s1b` | −$2 (-0.03; 4.2% late) | 1 (2: 14.9% late) | none | none | none |
| Strategy48a | ES | `s1b` | −$23 (-0.78; 0.1% late) | 6 (8: 10.6% late) | none | none | none |
| Strategy48c | ES | `s1b` | −$13 (-0.82; 0.0% late) | 100 (end of the ladder) | none | none | none |
| Strategy48d | NQ | `s1b` | −$2 (-0.03; 4.2% late) | 1 (2: 14.9% late) | none | none | none |
| Strategy48d | ES | `s1b` | −$23 (-0.78; 0.1% late) | 6 (8: 10.6% late) | none | none | none |
| Strategy49_B_Enhanced | NQ | `s1h` | −$3 (-0.22; 25.0% late) | none (1: 25.0% late) | none | none | none |
| Strategy49_B_Enhanced | ES | `s1h` | −$0 (-0.00; 1.0% late) | 6 (8: 15.4% late) | none | none | none |
| Strategy5 | ES | `s1` | not priced | none (1 not priced) | none | none | none |
| Strategy50c1rev | NQ | `s1b` | not priced | none (1 not priced) | none | none | none |
| Strategy53 | ES | `s1b` | −$1 (-0.04; 0.0% late) | 15 (20: 11.2% late) | none | none | none |
| Strategy56c | NQ | `s1b` | not priced | none (1 not priced) | none | none | none |
| Strategy56c | ES | `s1b` | −$9 (-0.14; 0.1% late) | 20 (25: 11.3% late) | none | none | none |
| Strategy59 | ES | `s1b` | −$18 (-0.34; 0.0% late) | 50 (75: 22.0% late) | none | none | none |
| Strategy5_A_Enhanced | ES | `s1h` | −$0 (-0.04; 0.0% late) | 100 (end of the ladder) | none | none | none |
| Strategy61d | ES | `s1` | −$2 (-0.08; 0.0% late) | 3 (4 not priced) | none | none | none |
| Strategy62 | ES | `s1b` | −$31 (-0.58; 0.1% late) | 50 (75: 19.0% late) | none | none | none |
| Strategy63a | NQ | `s1b` | −$1 (-0.05; 0.4% late) | 8 (10: 11.0% late) | none | none | none |
| Strategy63b | ES | `s1` | −$2 (-0.23; 0.0% late) | 50 (75: 19.0% late) | none | none | none |
| Strategy64b | NQ | author's settings | −$8 (-0.59; 2.0% late) | 1 (2: 10.2% late) | none | none | none |
| Strategy64b | ES | author's settings | −$1 (-0.05; 0.0% late) | 12 (15: 14.2% late) | none | none | none |
| Strategy67min12 | NQ | `s1` | −$2 (-0.16; 6.1% late) | 1 (2: 12.4% late) | none | none | none |
| Strategy67min13 | NQ | `s1` | not priced | none (1 not priced) | none | none | none |
| Strategy67min13 | ES | `s1` | not priced | none (1 not priced) | none | none | none |
| Strategy67min14 | NQ | `s1b` | −$1 (-0.08; 3.7% late) | 2 (3: 17.3% late) | none | none | none |
| Strategy69v2 | NQ | `s1b` | −$2 (-0.19; 1.6% late) | 1 (2: 11.9% late) | none | none | none |
| Strategy6_A_Enhanced | ES | `s1b` | −$2 (-0.12; 0.0% late) | 50 (75: 23.4% late) | none | none | none |
| Strategy6_B_Enhanced | ES | `s1h` | not priced | none (1 not priced) | none | none | none |
| Strategy732019to2020 | NQ | `s1` | not priced | none (1 not priced) | none | none | none |
| Strategy732019to2020 | ES | `s1` | not priced | none (1 not priced) | none | none | none |
| Strategy732023to2024 | NQ | `s1b` | not priced | none (1 not priced) | none | none | none |
| Strategy732023to2024 | ES | `s1b` | not priced | none (1 not priced) | none | none | none |
| Strategy732023to2024v3 | NQ | `s1` | $278 (0.17; 28.2% late) | none (1: 28.2% late) | none | none | none |
| Strategy78c1unlocked | ES | `s1` | −$2 (-0.30; 0.0% late) | 3 (4: 14.5% late) | none | none | none |
| Strategy78scalper2 | NQ | `s1` | $2 (0.19; 13.0% late) | none (1: 13.0% late) | none | none | none |
| Strategy78scalper2 | ES | `s1` | −$4 (-0.62; 1.5% late) | 2 (3: 12.5% late) | none | none | none |
| Strategy79 | ES | `s1` | −$103 (-0.67; 0.2% late) | 15 (20: 10.9% late) | none | none | none |
| Strategy92 | NQ | `s1` | −$53 (-0.53; 0.1% late) | 8 (10: 10.7% late) | none | none | none |
| Strategy92 | ES | `s1` | −$9 (-0.18; 0.0% late) | 50 (75: 15.5% late) | none | none | none |
| Strategy94 | NQ | `s1` | −$3 (-0.21; 7.8% late) | 1 (2: 20.3% late) | none | none | none |
| Strategy94 | ES | `s1` | −$3 (-0.44; 1.1% late) | 3 (4: 13.7% late) | none | none | none |
| Strategy94_Enhanced | NQ | `s1` | −$0 (-0.00; 6.9% late) | 1 (2: 22.0% late) | none | none | none |
| Strategy94_Enhanced | ES | `s1` | −$2 (-0.31; 1.5% late) | 4 (5: 13.2% late) | none | none | none |
| Strategy94v2 | NQ | `s1` | not priced | none (1 not priced) | none | none | none |
| Strategy94v2 | ES | `s1` | −$8 (-0.78; 1.0% late) | 3 (4: 10.2% late) | none | none | none |
| Strategy94v3 | NQ | `s1` | $90 (0.73; 10.5% late) | none (1: 10.5% late) | none | none | none |
| Strategy96NQ | NQ | author's settings | $43 (0.61; 12.5% late) | none (1: 12.5% late) | none | none | none |
| VWAPROC_ADXStrategy | NQ | author's settings | −$1 (-0.24; 0.0% late) | 8 (10: 14.3% late) | none | none | none |
| VWAPROC_ADXStrategy | ES | author's settings | −$3 (-0.36; 0.0% late) | 15 (20: 25.0% late) | none | none | none |
| WyckoffStrategy | ES | author's settings | −$69 (-1.60; 0.0% late) | 10 (12: 11.0% late) | none | none | none |
| keyed 159 | ES | `s2c` | −$17 (-0.45; 0.0% late) | 100 (end of the ladder) | none | none | none |
| keyed 210A | ES | `s2` | −$8 (-0.12; 0.0% late) | 50 (75: 26.3% late) | none | none | none |
| keyed 5 Enhanced | NQ | `s1b` | not priced | none (1 not priced) | none | none | none |
| keyed 5 Enhanced | ES | `s1b` | not priced | none (1 not priced) | none | none | none |
| keyed 210B | ES | `s2` | −$8 (-0.09; 0.0% late) | 50 (75: 22.9% late) | none | none | none |
| keyed 130 | NQ | `s1b` | −$3 (-0.16; 0.4% late) | 10 (12: 14.4% late) | none | none | none |
| keyed 130 | ES | `s1b` | −$6 (-0.58; 0.0% late) | 50 (75: 33.5% late) | none | none | none |
| keyed 4 Enhanced | ES | `s1` | −$4 (-0.08; 0.3% late) | 50 (75: 23.9% late) | none | none | none |
| keyed 4455 | NQ | `s1` | $1 (0.02; 11.1% late) | none (1: 11.1% late) | none | none | none |
| keyed 4455 | ES | `s1` | −$4 (-0.23; 0.0% late) | 2 (3: 20.1% late) | none | none | none |
| keyed 133 | NQ | author's settings | −$7 (-0.41; 38.4% late) | none (1: 38.4% late) | none | none | none |
| keyed 133 | ES | author's settings | −$35 (-2.79; 0.3% late) | 2 (3: 13.0% late) | none | none | none |
| keyed 101v2 | ES | `s1` | −$0 (-0.03; 0.0% late) | 50 (75: 19.5% late) | none | none | none |
| keyed 3 Enhanced (February) | NQ | `s1` | −$9 (-0.17; 0.4% late) | 2 (3: 16.7% late) | none | none | none |
| keyed 3 Enhanced (February) | ES | `s1` | −$37 (-1.37; 0.0% late) | 8 (10: 14.0% late) | none | none | none |
| keyed 3 Enhanced (July) | NQ | `s1` | not priced | none (1 not priced) | none | none | none |
| keyed 3 Enhanced (July) | ES | `s1` | not priced | none (1 not priced) | none | none | none |
| keyed 131 | NQ | `s1c` | −$4 (-0.15; 0.0% late) | 10 (12 not priced) | none | none | none |
| keyed 131 | ES | `s1c` | not priced | none (1 not priced) | none | none | none |
| keyed 112 | NQ | `s1` | −$52 (-1.27; 0.7% late) | 2 (3: 19.4% late) | none | none | none |
| keyed 112 | ES | `s1` | −$26 (-1.20; 0.0% late) | 6 (8: 11.0% late) | none | none | none |

The single pages of the author's classes (linked from the [README](README.md) and the [catalogue](../CATALOGUE.md)) give, for every class and market, these sizes with the result at each and the share of orders above the participation limit at one contract.
