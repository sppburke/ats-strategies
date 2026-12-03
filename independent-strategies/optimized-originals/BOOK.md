# The optimized ATS strategies as one book

Written 2026-12-01 20:15 Central by the study's generator (`book_page.py`). The tables show how much capital the author's open-source classes and the open-source replicas of the keyed strategies could carry together in the model, using the decisions available at the time and the exclusions below.
The 2026-12-01 edition predates the delivery of Strategy93 and the last MNQ and MES worked-order ledgers on 2026-12-02 ([decision log](DECISIONS.md)).

## What this page says about 50 million dollars

- **Orders sent at once, every position inside the model's own participation limit: $8.7 million** (67 positions on NQ and ES, $3,093 a day, Sharpe 1.13, before 2024 0.11; 17% of 50 million). With the tested candidate of each class and market that suits the limit best: $11.1 million (97 positions, $4,327 a day, Sharpe 1.24). On the micros instead: $0.35 million and $0.41 million. This is what the model's participation rule allows, not a demonstrated capacity.
- **The sizes that keep 90% of the one-contract Sharpe ratio are no capacity**, although their volatility equivalent is $1,039.9 million: 272 of the 311 positions are larger than their participation limit, and Strategy25 alone (150 an entry on NQ, limit 0, 150 an entry on ES, limit 0, up to five entries at once, so 750 contracts on each) brings 73% of the net result and 91% of the variance.
- **With the same risk limit for every position 50 million are reached** with 296 positions sent at once ($36,851 a day, Sharpe 2.04; sizes without regard to the participation limit) and with 276 positions whose orders are worked over ten minutes inside the model's volume limits ($35,503 a day, Sharpe 2.14, before 2024 1.38). The classes have no setting that works an order. The add-on in [`order-worker/`](../order-worker/README.md) carries their positions to another account and works the orders (simulated accounts, tried in Playback only), and the replay of such orders is a model too.
- **In sample.** All settings were chosen on the same history. Settings chosen from earlier years and read in later ones earned nothing as a whole; chosen classes did better on NQ (section "What settings chosen from earlier years earned in later ones").
- **Not verified by anything on this page:** real fills and the place in the queue, the impact of the versions' orders on each other, margin, and whether the prices of the last eight years say anything about the next. The capacity model itself was set up with another criterion (80% of the gross dollars and 90% of the gross Sharpe ratio kept on sessions not used for fitting, `CAPACITY_MODEL.md` of the study); the tables here keep a share of the net Sharpe ratio on the same history.

## How to read it

- *Size* is the number of contracts up to which the cost model (fees, half-spread, market impact; not measurements of real fills) keeps 90% or two thirds of the one-contract Sharpe ratio.
- *Capital* is the account size at which the daily standard deviation of the position or of the whole book is 0.5% of it. It is a historical volatility equivalent, not a margin or a tested account size. The
  book's capital is smaller than the sum of the single ones because most strategies' days are nearly uncorrelated (mean correlation 0.04). Some are not: the largest correlation is 1.00 (versions that are nearly the same strategy, held twice in these two tables; the
  section with the same risk limit holds only one of such a pair), and where one class makes most of the risk the book's Sharpe ratio is below that of many of its parts.
- *Most contracts at one moment*: the largest sum of long and short contracts, and in brackets the largest net number, which is reached at a moment of its own.
- Not in the book: Strategy253 (all trades on or after 2026-06-16), Strategy33 (all trades on or after 2025-11-25), Strategy34 (all trades on or after 2025-11-23), Strategy35 (all trades on or after 2025-11-25), Strategy37 (all trades on or after 2025-11-23), Strategy38 (all trades on or after 2025-12-15), Strategy65 (all trades on or after 2025-11-25), Strategy65rev (all trades on or after 2025-11-27), Strategy66 (all trades on or after 2025-12-01), Strategy71Energy (all trades on or after 2025-11-26), Strategy71Equities (all trades on or after 2025-11-24), Strategy71Metals (all trades on or after 2025-12-21), Strategy72Equities (all trades on or after 2025-12-15), Strategy74 (all trades on or after 2025-11-23), Strategy76 (all trades on or after 2025-11-23), Strategy81Long (all trades on or after 2025-11-26), Strategy85v3 (its signal is an artifact of two back-adjusted series), Strategy89 (all trades on or after 2025-11-26), Strategy89_Enhanced (all trades on or after 2025-11-26), Strategy91 (a position held for years). The first kind has idle years that would make its daily standard deviation, and every size rule that uses it, far too small.
- Not in the book either, market by market, because the gross profit of the delivered settings there depends on the order of prices inside single minutes (a sensitivity test: trades opened and closed at one exported time stamp, followed through the
  one-minute prices, the undecided ones counted as losses; the README describes the rule adopted on 2026-12-01 at 06:45): MNQ: Strategy101, Strategy108; ES: Strategy108, Strategy3v2; MES: Strategy108, Strategy3v2, WyckoffStrategy.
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
| 90% of the Sharpe ratio kept | 311 | $1,341,833,000 | $257,394 | 0.79 | $162,285 (0.62) | $422,778 (1.01) | $1,039,922,487 | $114,205,753 | 0.05 (1.00) | NQ 1149 (net 1139), ES 1131 (net 1097) |
| two thirds kept | 311 | $2,637,628,019 | $458,992 | 1.00 | $225,599 (0.66) | $864,839 (1.42) | $1,453,141,440 | $133,465,895 | 0.05 (1.00) | NQ 2386 (net 2378), ES 2791 (net 2678) |
| within the participation limit, each class-market at the smaller of its limit size and its most profitable size | 67 | $21,825,804 | $3,093 | 1.13 | $232 (0.11) | $8,067 (2.30) | $8,678,772 | $820,144 | 0.05 (0.79) | NQ 14 (net 13), ES 62 (net 57) |
| two thirds kept, cut to the participation limit | 67 | $19,384,723 | $3,007 | 1.28 | $419 (0.23) | $7,507 (2.46) | $7,474,581 | $699,576 | 0.05 (0.79) | NQ 14 (net 13), ES 48 (net 43) |
| within the participation limit, the best tested candidate of each class and market for that size | 97 | $28,728,392 | $4,327 | 1.24 | $1,134 (0.42) | $9,879 (2.17) | $11,120,386 | $970,733 | 0.04 (0.78) | NQ 17 (net 17), ES 74 (net 70) |

The last row takes, for every class and market, the candidate of the final comparison that nets most a day at the smaller of the limit's size and its most profitable size (named on the class's page with its settings): (for 8 of the 97 positions the delivered version itself does not pay at one contract) keyed 115 NQ `s2c` (delivered: `s1c`) 2 contracts, $486 a day; keyed 115 ES `s2c` (delivered: `s1c`) 8 contracts, $360 a day; Strategy3_B_Enhanced ES `s2` 2 contracts, $247 a day; Strategy3_C_Enhanced ES `s1b` (delivered: `s2`) 5 contracts, $207 a day; Strategy3_C_Enhanced NQ `s2` 1 contract, $137 a day; Strategy61b ES `s1` (delivered: `s2`) 2 contracts, $136 a day; Strategy3_A_Enhanced ES `s1h` 5 contracts, $134 a day; Strategy15c_Enhanced ES `s2` 3 contracts, $120 a day; keyed 159 NQ `s2c` 3 contracts, $119 a day; Strategy42_A_Enhanced ES `s1h` (delivered: `s2`) 9 contracts, $119 a day; keyed 134 NQ `s1c` 3 contracts, $106 a day; AIStrategy9LongandShort ES `s1` (delivered: `s2`) 1 contract, $99 a day; Strategy9_Enhanced ES `s1b` 2 contracts, $91 a day; Strategy106_A_Enhanced NQ `s2` (delivered: `s1b`) 1 contract, $89 a day; and 83 smaller ones.

**Towards 50 million dollars.** The book at sizes between the two rules (geometric steps from the 90% size to the two-thirds size of every class-market):

| Sizes | Capital at 0.5% a day | Net a day | a year, % of that capital | Sharpe | Net a day since 2024 | Sharpe since 2024 | Largest drawdown, % of the capital |
|---|---:|---:|---:|---:|---:|---:|---:|
| 90% rule | $1,039,922,487 | $257,394 | 6.2% | 0.79 | $422,778 | 1.01 | 11.0% |
| a quarter of the way | $1,070,955,336 | $280,343 | 6.6% | 0.83 | $469,282 | 1.09 | 10.7% |
| half way | $1,137,094,773 | $322,160 | 7.1% | 0.90 | $556,193 | 1.20 | 10.2% |
| three quarters | $1,246,676,303 | $379,552 | 7.7% | 0.97 | $680,714 | 1.32 | 9.7% |
| two-thirds rule | $1,453,141,440 | $458,992 | 8.0% | 1.00 | $864,839 | 1.42 | 9.2% |

The volatility equivalent passes 50 million at the sizes "90% rule", far above what the participation limit allows (first section of this page): these rows show how the Sharpe ratio and the capital move with size, not what could be traded.

**Only where the evidence is strongest** (the class-markets of the author's classes whose walk-forward score in the first search and whose mean score over five neighbouring bar lengths (four for Strategy40) are both at least 0.5, listed in the [README](README.md); chosen with those tests in view, so these figures are still in sample): AutoStrategy101 NQ, AutoStrategy55 NQ, AutoStrategy77 ES, AutoStrategy77 NQ, AutoStrategy78 NQ, CHAuthorityVWAP_Simple_Fixed ES, Manus NQ, Strategy1 NQ, Strategy13 NQ, Strategy14 NQ, Strategy25 ES, Strategy25 NQ, Strategy3 NQ, Strategy40 NQ, Strategy57 ES, Strategy57 NQ, Strategy6 NQ, Strategy61b ES, Strategy63f NQ, Strategy63g ES, Strategy63g NQ, Strategy6_B_Enhanced NQ, Strategy83b NQ, Strategy9_Enhanced NQ.

| Sizes | Class-markets | Capital at 0.5% a day | Net a day | a year, % of that capital | Sharpe | Net a day since 2024 | Sharpe since 2024 | Largest drawdown, % of the capital |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 90% rule | 24 | $957,134,793 | $197,131 | 5.2% | 0.65 | $304,301 | 0.80 | 11.8% |
| a quarter of the way | 24 | $961,438,026 | $201,276 | 5.3% | 0.66 | $311,902 | 0.82 | 11.7% |
| half way | 24 | $969,226,449 | $208,853 | 5.4% | 0.68 | $325,912 | 0.85 | 11.5% |
| three quarters | 24 | $981,595,944 | $219,017 | 5.6% | 0.71 | $345,501 | 0.89 | 11.2% |
| two-thirds rule | 24 | $1,003,021,796 | $232,980 | 5.9% | 0.74 | $373,325 | 0.93 | 10.8% |

| Strategy | Market | Sharpe at one contract | Size (90%) | Net a day | Capital | Size (two thirds) | Net a day | Capital |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy25 | NQ | 0.64 | 150+ | $118,137 | $648,421,694 | 150+ | $118,137 | $648,421,694 |
| Strategy25 | ES | 0.69 | 150+ | $68,514 | $341,716,355 | 150+ | $68,514 | $341,716,355 |
| AutoStrategy83 | NQ | 0.85 | 20 | $5,514 | $22,753,367 | 150+ | $30,655 | $168,555,247 |
| Strategy40rev | NQ | 0.99 | 14 | $3,046 | $10,827,077 | 110 | $17,699 | $85,169,593 |
| AutoStrategy83 | ES | 0.61 | 29 | $4,075 | $23,614,660 | 150+ | $17,337 | $121,630,757 |
| Strategy40rev | ES | 1.08 | 27 | $3,371 | $11,042,892 | 150+ | $15,248 | $61,349,000 |
| AutoStrategy77 | ES | 1.26 | 27 | $1,922 | $5,386,389 | 150+ | $8,637 | $29,781,071 |
| AutoStrategy77 | NQ | 1.09 | 12 | $1,375 | $4,429,146 | 84 | $7,082 | $30,809,232 |
| Strategy95 | NQ | 0.95 | 14 | $1,270 | $4,706,241 | 101 | $6,755 | $33,775,084 |
| AutoStrategy55 | NQ | 0.79 | 12 | $1,207 | $5,391,106 | 88 | $6,521 | $39,411,518 |
| Strategy96NQ | NQ | 0.57 | 150+ | $5,634 | $32,796,570 | 150+ | $5,634 | $32,796,570 |
| Strategy61b | ES | 1.10 | 15 | $963 | $3,071,188 | 113 | $5,363 | $23,107,368 |
| Strategy83b | NQ | 1.10 | 14 | $753 | $2,396,428 | 107 | $4,216 | $18,196,096 |
| Strategy39_Enhanced | ES | 0.67 | 15 | $691 | $3,634,353 | 111 | $3,797 | $26,927,048 |
| Strategy15c_Enhanced | ES | 0.81 | 16 | $591 | $2,579,755 | 121 | $3,299 | $19,427,694 |
| AIStrategy9LongandShort | ES | 0.86 | 7 | $629 | $2,570,304 | 47 | $3,107 | $17,245,581 |
| AIStrategy9LongandShort | NQ | 0.92 | 4 | $701 | $2,644,372 | 24 | $3,089 | $15,852,283 |
| Strategy40 | NQ | 0.95 | 8 | $658 | $2,426,144 | 51 | $3,006 | $15,038,354 |
| Strategy66a | ES | 0.86 | 12 | $553 | $2,264,674 | 87 | $2,962 | $16,374,604 |
| Strategy6 | NQ | 1.33 | 3 | $915 | $2,416,034 | 13 | $2,936 | $10,491,732 |
| Strategy43 | NQ | 1.15 | 4 | $716 | $2,163,855 | 22 | $2,903 | $11,910,240 |
| AutoStrategy55 | ES | 0.63 | 13 | $519 | $2,899,101 | 96 | $2,830 | $21,375,268 |
| Strategy66a | NQ | 0.92 | 7 | $583 | $2,234,926 | 43 | $2,656 | $13,721,036 |
| AutoStrategy33 | ES | 0.83 | 7 | $557 | $2,357,127 | 45 | $2,638 | $15,139,930 |
| Strategy45 | ES | 1.09 | 14 | $457 | $1,473,019 | 105 | $2,520 | $10,986,795 |
| Strategy3_B_Enhanced | NQ | 1.42 | 3 | $767 | $1,889,921 | 13 | $2,495 | $8,220,658 |
| Strategy41a | NQ | 0.66 | 8 | $507 | $2,700,302 | 52 | $2,449 | $17,632,578 |
| Strategy61b | NQ | 0.86 | 6 | $565 | $2,310,518 | 34 | $2,383 | $13,117,536 |
| Strategy9_Enhanced | NQ | 1.24 | 4 | $594 | $1,670,671 | 21 | $2,318 | $8,799,791 |
| AutoStrategy | ES | 0.74 | 8 | $475 | $2,255,140 | 51 | $2,241 | $14,378,487 |
| Strategy39 | ES | 0.55 | 11 | $438 | $2,796,831 | 76 | $2,236 | $19,237,020 |
| Strategy39 | NQ | 0.57 | 7 | $435 | $2,671,803 | 47 | $2,137 | $17,843,882 |
| Strategy46c | NQ | 0.97 | 29 | $506 | $1,833,480 | 150+ | $2,092 | $9,293,532 |
| Strategy3_B_Enhanced | ES | 1.15 | 4 | $467 | $1,420,292 | 22 | $1,896 | $7,838,148 |
| Strategy46c | ES | 1.04 | 95 | $1,229 | $4,169,279 | 150+ | $1,868 | $6,552,257 |
| Strategy40 | ES | 0.77 | 9 | $401 | $1,835,164 | 58 | $1,862 | $11,508,960 |
| Strategy59 | NQ | 0.84 | 5 | $355 | $1,462,929 | 31 | $1,613 | $9,060,422 |
| AutoStrategy93 | ES | 1.01 | 7 | $372 | $1,291,359 | 39 | $1,515 | $7,126,862 |
| Strategy95 | ES | 0.55 | 10 | $289 | $1,867,987 | 69 | $1,475 | $12,860,586 |
| Strategy61a | ES | 0.85 | 76 | $795 | $3,290,402 | 150+ | $1,475 | $6,445,841 |
| AutoStrategy81 | NQ | 0.61 | 2 | $555 | $3,149,587 | 7 | $1,453 | $11,015,409 |
| AutoStrategy | NQ | 0.69 | 4 | $388 | $1,961,918 | 20 | $1,430 | $9,806,227 |
| Strategy2 | NQ | 0.92 | 4 | $393 | $1,507,348 | 19 | $1,387 | $7,169,983 |
| AutoStrategy81 | ES | 0.62 | 2 | $348 | $1,884,891 | 11 | $1,381 | $10,346,969 |
| Strategy26 | NQ | 0.78 | 4 | $368 | $1,666,993 | 19 | $1,303 | $7,926,184 |
| Strategy24 | ES | 0.76 | 5 | $266 | $1,223,048 | 33 | $1,281 | $8,076,016 |
| Strategy24 | NQ | 0.70 | 3 | $311 | $1,527,956 | 17 | $1,276 | $8,663,503 |
| Strategy42 | ES | 0.84 | 5 | $253 | $1,040,859 | 34 | $1,262 | $7,100,444 |
| AutoStrategy93 | NQ | 1.10 | 3 | $347 | $1,085,330 | 14 | $1,200 | $5,066,534 |
| Strategy14 | NQ | 0.90 | 2 | $364 | $1,380,246 | 9 | $1,190 | $6,238,692 |
| Strategy51 | ES | 0.79 | 9 | $241 | $1,072,260 | 60 | $1,185 | $7,114,999 |
| Strategy30 | NQ | 0.70 | 4 | $299 | $1,497,485 | 21 | $1,161 | $7,853,334 |
| Strategy32 | NQ | 0.81 | 4 | $286 | $1,222,709 | 22 | $1,157 | $6,715,927 |
| Strategy50c1 | NQ | 0.69 | 6 | $247 | $1,262,505 | 38 | $1,145 | $7,939,714 |
| Strategy732023to2024v3 | ES | 0.32 | 2 | $572 | $6,217,551 | 5 | $1,132 | $15,610,244 |
| Strategy1 | NQ | 0.92 | 2 | $310 | $1,144,610 | 10 | $1,125 | $5,750,960 |
| Strategy26 | ES | 0.67 | 5 | $227 | $1,182,465 | 33 | $1,095 | $7,818,710 |
| Strategy42_A_Enhanced | ES | 0.81 | 10 | $203 | $885,431 | 71 | $1,071 | $6,301,244 |
| AutoStrategy101 | NQ | 0.94 | 3 | $380 | $1,425,828 | 11 | $1,058 | $5,228,643 |
| Strategy49_A_Enhanced | NQ | 0.87 | 7 | $238 | $961,372 | 42 | $1,057 | $5,751,025 |
| AutoStrategy92 | NQ | 0.60 | 1 | $475 | $2,525,341 | 3 | $1,057 | $7,577,799 |
| Strategy46 | ES | 0.60 | 6 | $216 | $1,266,988 | 40 | $1,057 | $8,438,823 |
| AutoStrategy98 | NQ | 0.94 | 4 | $230 | $848,067 | 25 | $1,046 | $5,288,703 |
| Strategy51 | NQ | 0.70 | 5 | $238 | $1,185,550 | 29 | $1,014 | $6,851,476 |
| Strategy44_Enhanced | NQ | 0.98 | 4 | $225 | $797,176 | 24 | $989 | $4,780,998 |
| Strategy39_Enhanced | NQ | 0.45 | 5 | $234 | $1,817,792 | 28 | $967 | $10,126,051 |
| Strategy732019to2020 | NQ | 0.88 | 6 | $218 | $873,616 | 35 | $939 | $5,083,232 |
| Strategy5 | ES | 0.69 | 7 | $180 | $911,231 | 49 | $923 | $6,379,342 |
| Strategy66b | NQ | 0.73 | 2 | $337 | $1,586,029 | 7 | $890 | $5,558,033 |
| Strategy50c1 | ES | 0.56 | 9 | $175 | $1,100,958 | 62 | $887 | $7,556,658 |
| AutoStrategy97 | ES | 0.41 | 1 | $298 | $2,296,734 | 4 | $863 | $9,184,095 |
| Strategy11 | NQ | 0.81 | 2 | $329 | $1,407,775 | 7 | $849 | $4,945,727 |
| Strategy61a | NQ | 0.50 | 16 | $155 | $1,095,165 | 118 | $837 | $7,972,898 |
| Strategy46 | NQ | 0.61 | 4 | $228 | $1,310,445 | 19 | $806 | $6,221,257 |
| AutoStrategy97 | NQ | 0.36 | 1 | $478 | $4,206,020 | 2 | $758 | $8,410,271 |
| Strategy60 | NQ | 1.12 | 2 | $383 | $1,200,515 | 5 | $749 | $3,007,311 |
| Strategy77c_B_Enhanced | NQ | 0.74 | 2 | $237 | $1,102,766 | 8 | $703 | $4,431,652 |
| Strategy49 | NQ | 0.83 | 3 | $199 | $832,716 | 14 | $682 | $3,884,372 |
| Strategy41a | ES | 0.37 | 6 | $138 | $1,312,213 | 40 | $679 | $8,765,981 |
| Strategy62 | NQ | 0.66 | 4 | $154 | $813,399 | 24 | $672 | $4,867,204 |
| Strategy46e | ES | 0.51 | 5 | $145 | $994,561 | 31 | $664 | $6,158,372 |
| keyed 115 | NQ | 1.10 | 2 | $291 | $925,497 | 6 | $661 | $2,786,190 |
| AutoStrategy78 | NQ | 0.77 | 2 | $217 | $965,844 | 8 | $650 | $3,874,671 |
| Strategy82 | NQ | 1.03 | 4 | $181 | $620,461 | 19 | $635 | $2,940,003 |
| Strategy23 | ES | 0.95 | 4 | $178 | $657,371 | 19 | $631 | $3,122,316 |
| Strategy5 | NQ | 0.67 | 4 | $160 | $832,151 | 21 | $622 | $4,377,927 |
| keyed 120a (June) | NQ | 0.68 | 2 | $241 | $1,221,427 | 7 | $619 | $4,281,367 |
| Strategy732023to2024v3 | NQ | 0.20 | 1 | $402 | $6,466,521 | 2 | $618 | $12,970,644 |
| Strategy3_D_Enhanced | NQ | 0.90 | 1 | $214 | $750,922 | 4 | $607 | $3,019,338 |
| Strategy29 | NQ | 0.65 | 2 | $236 | $1,259,602 | 7 | $604 | $4,415,905 |
| AutoStrategy94 | ES | 0.37 | 1 | $214 | $1,839,452 | 4 | $602 | $7,360,203 |
| AutoStrategy78 | ES | 0.70 | 3 | $200 | $998,182 | 12 | $598 | $4,004,150 |
| Strategy13 | NQ | 0.72 | 1 | $170 | $749,326 | 5 | $598 | $3,766,309 |
| keyed 120a (June) | ES | 0.65 | 3 | $187 | $1,013,997 | 12 | $562 | $4,058,829 |
| Strategy83b | ES | 0.42 | 9 | $112 | $937,750 | 61 | $561 | $6,348,744 |
| AutoStrategy88 | NQ | 0.58 | 2 | $249 | $1,498,913 | 6 | $559 | $4,496,950 |
| Strategy1_Enhanced | NQ | 0.66 | 2 | $155 | $795,773 | 10 | $554 | $3,973,636 |
| Strategy57 | NQ | 0.98 | 3 | $151 | $531,204 | 15 | $548 | $2,639,403 |
| Strategy50i | NQ | 0.62 | 5 | $121 | $681,133 | 31 | $545 | $4,184,782 |
| Strategy84filter | NQ | 0.87 | 2 | $163 | $633,197 | 9 | $536 | $2,853,444 |
| CHAuthorityVWAP_Simple_Fixed | NQ | 0.98 | 3 | $166 | $589,265 | 13 | $536 | $2,541,309 |
| Strategy9_Enhanced | ES | 0.63 | 3 | $132 | $717,596 | 16 | $515 | $3,837,931 |
| AutoStrategy33 | NQ | 0.42 | 2 | $159 | $1,285,384 | 9 | $512 | $5,788,820 |
| Strategy6_B_Enhanced | NQ | 0.72 | 2 | $195 | $939,186 | 7 | $507 | $3,293,502 |
| Strategy732019to2020 | ES | 0.67 | 6 | $106 | $557,296 | 38 | $497 | $3,533,094 |
| Strategy50a1 | NQ | 0.54 | 3 | $143 | $926,773 | 14 | $495 | $4,316,324 |
| AutoStrategy101 | ES | 0.67 | 3 | $153 | $799,932 | 13 | $495 | $3,462,458 |
| Strategy6 | ES | 0.63 | 2 | $164 | $888,844 | 8 | $488 | $3,558,924 |
| Strategy105TheCat | NQ | 0.34 | 2 | $34 | $333,685 | 150+ | $488 | $4,277,481 |
| Strategy46e | NQ | 0.49 | 3 | $131 | $923,031 | 15 | $479 | $4,613,535 |
| Strategy28 | NQ | 0.58 | 2 | $186 | $1,107,352 | 7 | $478 | $3,879,217 |
| AutoStrategy98 | ES | 0.67 | 5 | $107 | $551,850 | 30 | $470 | $3,312,623 |
| Strategy50 | NQ | 0.53 | 3 | $154 | $1,014,265 | 12 | $464 | $4,052,292 |
| keyed 210A | NQ | 0.74 | 2 | $175 | $819,059 | 7 | $449 | $2,873,073 |
| Strategy49_A_Enhanced | ES | 0.51 | 8 | $84 | $580,509 | 57 | $440 | $4,124,227 |
| Strategy30 | ES | 0.49 | 4 | $112 | $792,802 | 21 | $433 | $4,161,951 |
| Strategy31 | NQ | 0.99 | 1 | $188 | $604,293 | 3 | $423 | $1,816,828 |
| Strategy50a1 | ES | 0.49 | 4 | $91 | $649,532 | 25 | $416 | $4,054,114 |
| Strategy52aRevised | NQ | 0.77 | 3 | $127 | $574,391 | 13 | $410 | $2,484,800 |
| Strategy62 | ES | 0.42 | 6 | $94 | $790,064 | 35 | $407 | $4,604,153 |
| Strategy77c_B_Enhanced | ES | 0.56 | 2 | $101 | $610,213 | 11 | $399 | $3,368,618 |
| AutoStrategy72 | NQ | 0.50 | 2 | $121 | $819,328 | 9 | $395 | $3,707,109 |
| keyed 210B | NQ | 0.68 | 1 | $112 | $526,711 | 5 | $385 | $2,641,895 |
| Strategy63c | ES | 0.79 | 9 | $74 | $326,521 | 61 | $374 | $2,231,971 |
| AutoStrategy76 | ES | 0.55 | 2 | $101 | $625,919 | 10 | $365 | $3,138,351 |
| Claude37 | NQ | 0.45 | 4 | $107 | $829,176 | 18 | $362 | $3,747,187 |
| Strategy8 | NQ | 0.59 | 1 | $169 | $911,200 | 3 | $353 | $2,734,222 |
| AutoStrategy92 | ES | 0.29 | 1 | $163 | $1,779,519 | 3 | $352 | $5,339,699 |
| AutoStrategy90 | NQ | 0.43 | 1 | $226 | $1,672,014 | 2 | $343 | $3,342,959 |
| AutoStrategy94 | NQ | 0.23 | 1 | $243 | $3,375,291 | 2 | $337 | $6,753,021 |
| Strategy56 | ES | 0.73 | 3 | $109 | $522,039 | 12 | $328 | $2,089,774 |
| AutoStrategy79 | NQ | 0.55 | 3 | $113 | $721,413 | 11 | $313 | $2,645,222 |
| Strategy87 | NQ | 0.82 | 5 | $71 | $304,289 | 30 | $305 | $1,773,641 |
| Strategy60 | ES | 0.70 | 2 | $134 | $666,390 | 6 | $303 | $2,002,237 |
| Strategy3_C_Enhanced | NQ | 0.73 | 1 | $137 | $595,301 | 3 | $294 | $1,795,896 |
| keyed 115 | ES | 0.80 | 2 | $110 | $474,987 | 7 | $285 | $1,667,110 |
| Strategy7202122 | ES | 0.58 | 2 | $123 | $743,390 | 6 | $278 | $2,231,206 |
| AutoStrategy90 | ES | 0.29 | 1 | $130 | $1,438,998 | 3 | $270 | $4,317,611 |
| Strategy3 | NQ | 0.65 | 1 | $179 | $875,329 | 2 | $267 | $1,754,959 |
| keyed 4 Enhanced | NQ | 0.41 | 2 | $74 | $621,228 | 10 | $265 | $3,107,873 |
| Strategy61d | NQ | 0.47 | 3 | $67 | $497,713 | 16 | $264 | $2,658,286 |
| Strategy63c | NQ | 0.83 | 4 | $67 | $276,360 | 21 | $258 | $1,460,082 |
| Strategy42_A_Enhanced | NQ | 0.52 | 3 | $79 | $534,288 | 13 | $255 | $2,318,114 |
| Strategy94v3 | NQ | 0.68 | 1 | $85 | $395,527 | 4 | $243 | $1,594,580 |
| Strategy15c_Enhanced | NQ | 0.35 | 3 | $86 | $866,617 | 11 | $241 | $3,176,685 |
| Strategy50 | ES | 0.42 | 3 | $63 | $522,984 | 15 | $235 | $2,613,704 |
| Strategy94v3 | ES | 0.71 | 2 | $87 | $421,240 | 7 | $232 | $1,480,990 |
| Strategy47 | ES | 0.90 | 4 | $63 | $242,250 | 20 | $228 | $1,190,665 |
| AutoStrategy88 | ES | 0.45 | 2 | $98 | $766,304 | 6 | $218 | $2,298,058 |
| Strategy50d | ES | 0.65 | 4 | $57 | $307,418 | 20 | $210 | $1,536,718 |
| Strategy8 | ES | 0.49 | 1 | $76 | $497,630 | 4 | $208 | $1,990,652 |
| Strategy54_Enhanced | NQ | 0.76 | 3 | $50 | $223,812 | 17 | $206 | $1,272,386 |
| keyed 3 Enhanced (July) | NQ | 0.46 | 1 | $88 | $609,753 | 3 | $196 | $1,832,136 |
| keyed 134 | NQ | 0.59 | 2 | $76 | $442,660 | 7 | $194 | $1,550,161 |
| Strategy43 | ES | 0.37 | 2 | $63 | $585,639 | 8 | $184 | $2,345,124 |
| Manus | ES | 0.64 | 3 | $57 | $311,099 | 13 | $183 | $1,349,684 |
| keyed 1 Enhanced | NQ | 0.63 | 1 | $52 | $262,447 | 5 | $179 | $1,312,037 |
| keyed 120a Enhanced (July) | NQ | 0.37 | 1 | $63 | $551,454 | 4 | $170 | $2,208,784 |
| Strategy60a | NQ | 0.67 | 1 | $106 | $501,365 | 2 | $168 | $1,003,301 |
| Strategy56 | NQ | 0.55 | 1 | $49 | $287,706 | 5 | $167 | $1,440,055 |
| Strategy2v2 | NQ | 0.46 | 2 | $62 | $456,772 | 7 | $164 | $1,601,679 |
| AutoStrategy63 | NQ | 0.35 | 3 | $54 | $535,518 | 12 | $163 | $2,141,514 |
| Manus | NQ | 0.69 | 2 | $71 | $351,310 | 6 | $162 | $1,056,079 |
| Strategy66b | ES | 0.34 | 1 | $46 | $425,989 | 5 | $159 | $2,132,009 |
| Strategy6_A_Enhanced | NQ | 0.64 | 2 | $69 | $374,372 | 6 | $156 | $1,123,764 |
| Strategy1_Enhanced | ES | 0.34 | 2 | $48 | $474,815 | 9 | $154 | $2,135,915 |
| Strategy28 | ES | 0.39 | 2 | $67 | $600,323 | 6 | $153 | $1,801,719 |
| Strategy9 | NQ | 0.49 | 1 | $92 | $595,729 | 2 | $149 | $1,193,346 |
| Strategy3_A_Enhanced | NQ | 0.56 | 1 | $68 | $384,899 | 3 | $145 | $1,157,127 |
| keyed 159 | NQ | 0.68 | 1 | $52 | $240,699 | 4 | $142 | $954,468 |
| Strategy50d | NQ | 0.53 | 2 | $46 | $299,466 | 8 | $137 | $1,198,135 |
| Strategy3_D_Enhanced | ES | 0.48 | 1 | $61 | $399,509 | 3 | $135 | $1,201,150 |
| Strategy3_A_Enhanced | ES | 0.54 | 2 | $68 | $441,592 | 5 | $134 | $1,105,247 |
| AIStrategy6ShortandLong | NQ | 0.62 | 1 | $90 | $461,619 | 2 | $133 | $920,427 |
| Strategy69 | ES | 0.56 | 3 | $44 | $274,938 | 12 | $130 | $1,099,233 |
| Strategy7202122 | NQ | 0.38 | 1 | $82 | $688,995 | 2 | $129 | $1,378,573 |
| Strategy13 | ES | 0.36 | 1 | $47 | $414,413 | 4 | $129 | $1,662,807 |
| AutoStrategy76 | NQ | 0.36 | 1 | $60 | $535,566 | 3 | $128 | $1,610,917 |
| keyed 5 Enhanced | ES | 0.53 | 2 | $50 | $321,092 | 7 | $128 | $1,124,209 |
| Strategy12 | NQ | 0.46 | 1 | $126 | $872,548 | 1 | $126 | $872,548 |
| Strategy9 | ES | 0.46 | 1 | $47 | $321,595 | 4 | $125 | $1,289,247 |
| Strategy100 | NQ | 0.53 | 1 | $45 | $266,135 | 4 | $123 | $1,067,092 |
| Strategy6_B_Enhanced | ES | 0.46 | 2 | $62 | $477,486 | 5 | $122 | $1,194,753 |
| Strategy77c_A_Enhanced | NQ | 0.54 | 1 | $41 | $241,204 | 4 | $118 | $968,206 |
| Strategy10 | NQ | 0.50 | 1 | $79 | $503,654 | 2 | $118 | $1,008,114 |
| Strategy29 | ES | 0.33 | 1 | $34 | $322,205 | 5 | $117 | $1,612,329 |
| Strategy50f1 | ES | 0.81 | 3 | $39 | $169,547 | 12 | $115 | $673,794 |
| Strategy64c | NQ | 0.58 | 2 | $44 | $261,893 | 7 | $115 | $915,033 |
| Strategy11 | ES | 0.35 | 1 | $40 | $365,407 | 4 | $112 | $1,464,444 |
| Strategy49 | ES | 0.41 | 2 | $34 | $286,942 | 9 | $111 | $1,293,936 |
| Strategy52aRevised | ES | 0.56 | 3 | $40 | $253,868 | 11 | $111 | $928,052 |
| Strategy3_C_Enhanced | ES | 0.47 | 1 | $48 | $326,879 | 3 | $104 | $983,918 |
| Strategy69a | NQ | 0.56 | 1 | $30 | $167,792 | 5 | $100 | $835,889 |
| Strategy90 | NQ | 0.30 | 2 | $33 | $375,605 | 8 | $96 | $1,500,423 |
| Strategy2v2 | ES | 0.38 | 2 | $26 | $234,155 | 10 | $95 | $1,173,594 |
| Strategy69 | NQ | 0.47 | 1 | $27 | $182,695 | 5 | $92 | $912,693 |
| AutoStrategy72 | ES | 0.25 | 2 | $35 | $475,075 | 7 | $90 | $1,664,771 |
| keyed 2 Enhanced | ES | 0.96 | 3 | $23 | $82,018 | 16 | $90 | $441,132 |
| Strategy63h | ES | 0.51 | 6 | $21 | $149,189 | 33 | $88 | $820,647 |
| Claude37 | ES | 0.23 | 3 | $22 | $340,232 | 16 | $88 | $1,823,329 |
| AutoStrategy79 | ES | 0.30 | 1 | $26 | $277,180 | 4 | $74 | $1,109,418 |
| keyed 120a Enhanced (July) | ES | 0.26 | 1 | $25 | $306,233 | 4 | $72 | $1,225,935 |
| Strategy79 | NQ | 0.25 | 1 | $72 | $923,229 | 1 | $72 | $923,229 |
| Strategy53 | NQ | 0.67 | 1 | $25 | $118,068 | 4 | $68 | $476,944 |
| Strategy42 | NQ | 0.25 | 1 | $31 | $389,217 | 3 | $67 | $1,168,769 |
| AutoStrategy67 | NQ | 0.35 | 1 | $48 | $437,277 | 2 | $67 | $873,942 |
| Strategy5_A_Enhanced | ES | 0.62 | 3 | $19 | $109,633 | 14 | $66 | $510,987 |
| Strategy84filter | ES | 0.37 | 1 | $19 | $168,228 | 5 | $66 | $841,639 |
| Strategy106_A_Enhanced | NQ | 0.36 | 1 | $66 | $587,206 | 1 | $66 | $587,206 |
| keyed 3 Enhanced (July) | ES | 0.26 | 1 | $28 | $340,287 | 3 | $63 | $1,021,552 |
| Strategy56c | NQ | 0.39 | 1 | $45 | $365,442 | 2 | $62 | $731,107 |
| Strategy90 | ES | 0.19 | 3 | $17 | $310,028 | 15 | $62 | $1,548,757 |
| Strategy45 | NQ | 0.23 | 2 | $31 | $485,244 | 5 | $61 | $1,213,239 |
| Strategy50f1 | NQ | 0.63 | 1 | $19 | $96,832 | 4 | $56 | $385,113 |
| CHAuthorityVWAP_Simple_Fixed | ES | 0.34 | 2 | $20 | $204,728 | 7 | $52 | $715,804 |
| Strategy60a | ES | 0.38 | 1 | $34 | $284,294 | 2 | $51 | $568,801 |
| Strategy57 | ES | 0.42 | 2 | $20 | $162,558 | 7 | $50 | $567,700 |
| Strategy77c_A_Enhanced | ES | 0.31 | 1 | $15 | $152,860 | 5 | $50 | $765,615 |
| Strategy59 | ES | 0.20 | 2 | $19 | $315,370 | 7 | $49 | $1,104,236 |
| Strategy50i | ES | 0.25 | 3 | $15 | $214,655 | 13 | $48 | $926,743 |
| CHAuthorityVWAP_Touch | NQ | 0.87 | 2 | $21 | $86,327 | 6 | $48 | $255,829 |
| AutoStrategy67 | ES | 0.35 | 1 | $27 | $242,883 | 2 | $43 | $486,424 |
| keyed 134 | ES | 0.33 | 2 | $20 | $208,285 | 6 | $43 | $624,926 |
| Strategy48a | NQ | 0.14 | 5 | $42 | $977,530 | 6 | $43 | $1,142,999 |
| Strategy48d | NQ | 0.14 | 5 | $42 | $977,530 | 6 | $43 | $1,142,999 |
| Strategy62a | NQ | 0.42 | 2 | $18 | $153,678 | 6 | $42 | $461,860 |
| AutoStrategy63 | ES | 0.21 | 1 | $12 | $184,404 | 5 | $41 | $922,029 |
| Strategy36 | ES | 0.37 | 3 | $34 | $321,907 | 5 | $38 | $495,642 |
| Strategy3 | ES | 0.26 | 1 | $38 | $470,187 | 1 | $38 | $470,187 |
| keyed 112 | ES | 0.49 | 2 | $14 | $101,667 | 7 | $38 | $356,190 |
| Strategy32 | ES | 0.19 | 2 | $19 | $341,085 | 5 | $37 | $852,748 |
| keyed 131 | NQ | 0.57 | 1 | $27 | $148,991 | 2 | $36 | $297,676 |
| AutoStrategy99_Enhanced | ES | 0.58 | 3 | $9 | $52,544 | 16 | $34 | $280,402 |
| Strategy5_A_Enhanced | NQ | 0.39 | 2 | $16 | $145,218 | 5 | $31 | $362,704 |
| Strategy64c | ES | 0.34 | 2 | $13 | $138,185 | 6 | $31 | $413,835 |
| Strategy14 | ES | 0.17 | 1 | $20 | $374,992 | 2 | $31 | $750,628 |
| Strategy63g | ES | 0.41 | 3 | $10 | $83,100 | 11 | $27 | $304,692 |
| keyed 130 | NQ | 0.53 | 1 | $8 | $47,407 | 5 | $27 | $236,295 |
| Strategy63e | NQ | 0.67 | 1 | $7 | $34,908 | 5 | $27 | $174,850 |
| Strategy62a | ES | 0.44 | 2 | $8 | $63,834 | 9 | $27 | $286,729 |
| Stddev | NQ | 0.89 | 1 | $9 | $30,752 | 4 | $24 | $124,854 |
| GROK3 | NQ | 0.60 | 1 | $8 | $40,995 | 4 | $22 | $165,097 |
| keyed 120b (June) | ES | 0.17 | 1 | $11 | $202,386 | 3 | $22 | $607,281 |
| keyed 2 Enhanced | NQ | 0.47 | 1 | $9 | $61,385 | 3 | $20 | $184,886 |
| Strategy100 | ES | 0.21 | 1 | $10 | $145,992 | 3 | $20 | $438,487 |
| Strategy41 | ES | 0.40 | 1 | $7 | $54,854 | 4 | $20 | $220,508 |
| Strategy14_A_Enhanced | NQ | 0.49 | 1 | $12 | $81,125 | 2 | $20 | $162,035 |
| Strategy14_B_Enhanced | NQ | 0.31 | 1 | $12 | $122,443 | 2 | $19 | $244,733 |
| Strategy10 | ES | 0.20 | 1 | $17 | $269,356 | 1 | $17 | $269,356 |
| keyed 1 Enhanced | ES | 0.26 | 1 | $11 | $132,400 | 2 | $17 | $264,849 |
| Strategy47_C_Enhanced | ES | 0.44 | 1 | $6 | $42,431 | 4 | $17 | $169,116 |
| Strategy6_A_Enhanced | ES | 0.26 | 1 | $7 | $85,224 | 3 | $15 | $255,793 |
| Strategy106_B_Enhanced | NQ | 0.17 | 1 | $15 | $265,677 | 1 | $15 | $265,677 |
| Strategy0_A_Enhanced | NQ | 0.39 | 1 | $7 | $54,258 | 3 | $14 | $163,010 |
| Strategy0_A_Enhanced | ES | 0.42 | 2 | $7 | $60,289 | 5 | $14 | $151,326 |
| Strategy82 | ES | 0.20 | 1 | $5 | $78,627 | 4 | $14 | $314,678 |
| Strategy48c | NQ | 0.35 | 1 | $9 | $84,651 | 2 | $13 | $169,311 |
| Strategy2 | ES | 0.11 | 1 | $8 | $230,373 | 2 | $13 | $460,799 |
| Strategy87 | ES | 0.24 | 2 | $5 | $71,470 | 7 | $13 | $249,669 |
| Strategy63g | NQ | 0.24 | 1 | $4 | $58,545 | 4 | $13 | $234,535 |
| Strategy14_A_Enhanced | ES | 0.43 | 1 | $6 | $43,328 | 3 | $12 | $129,706 |
| AIStrategy6ShortandLong | ES | 0.13 | 1 | $12 | $280,681 | 1 | $12 | $280,681 |
| Strategy36 | NQ | 0.18 | 1 | $12 | $204,802 | 1 | $12 | $204,802 |
| Strategy108v2_A_Enhanced | NQ | 0.20 | 1 | $5 | $81,431 | 3 | $11 | $244,248 |
| Strategy106_A_Enhanced | ES | 0.11 | 1 | $10 | $304,850 | 1 | $10 | $304,850 |
| Strategy42_B_Enhanced | NQ | 0.40 | 1 | $6 | $51,950 | 2 | $10 | $103,682 |
| Strategy48 | NQ | 0.25 | 1 | $10 | $122,321 | 1 | $10 | $122,321 |
| Strategy50g1 | ES | 0.15 | 1 | $3 | $70,860 | 3 | $7 | $212,753 |
| Strategy63d | NQ | 0.54 | 1 | $4 | $21,056 | 3 | $7 | $62,741 |
| Strategy63h | NQ | 0.86 | 1 | $3 | $10,144 | 4 | $7 | $39,537 |
| Strategy14_B_Enhanced | ES | 0.19 | 1 | $4 | $72,972 | 2 | $7 | $145,891 |
| Strategy54_Enhanced | ES | 0.19 | 1 | $2 | $39,456 | 4 | $6 | $158,155 |
| Strategy44_Enhanced | ES | 0.13 | 1 | $4 | $96,083 | 2 | $6 | $192,234 |
| Strategy67min12 | NQ | 0.31 | 1 | $4 | $40,867 | 2 | $6 | $81,996 |
| Strategy41_Enhanced | NQ | 0.53 | 1 | $4 | $26,072 | 2 | $6 | $51,872 |
| Strategy50g1 | NQ | 0.10 | 1 | $4 | $137,182 | 2 | $6 | $274,538 |
| Strategy41 | NQ | 0.18 | 1 | $6 | $99,340 | 1 | $6 | $99,340 |
| Strategy63e | ES | 0.30 | 1 | $2 | $18,284 | 4 | $5 | $72,898 |
| CHAuthorityVWAP_Retest_v2 | NQ | 0.05 | 1 | $5 | $293,526 | 1 | $5 | $293,526 |
| Strategy94_Enhanced | NQ | 0.26 | 1 | $3 | $32,641 | 2 | $4 | $65,846 |
| Strategy47_C_Enhanced | NQ | 0.15 | 1 | $4 | $89,692 | 1 | $4 | $89,692 |
| Strategy69v2 | ES | 0.47 | 1 | $2 | $13,804 | 3 | $4 | $41,529 |
| Strategy31 | ES | 0.04 | 1 | $4 | $323,206 | 1 | $4 | $323,206 |
| Strategy94 | NQ | 0.26 | 1 | $4 | $48,296 | 1 | $4 | $48,296 |
| Strategy108 | NQ | 0.03 | 1 | $4 | $472,585 | 1 | $4 | $472,585 |
| Strategy67min16 | NQ | 0.51 | 1 | $2 | $12,889 | 2 | $3 | $24,909 |
| Strategy63a | NQ | 0.34 | 1 | $2 | $17,068 | 2 | $3 | $34,193 |
| Strategy69a | ES | 0.10 | 1 | $3 | $89,733 | 1 | $3 | $89,733 |
| Strategy94 | ES | 0.21 | 1 | $2 | $26,458 | 2 | $3 | $52,995 |
| Strategy732023to2024 | NQ | 0.04 | 1 | $3 | $222,346 | 1 | $3 | $222,346 |
| Strategy63f | NQ | 0.23 | 1 | $2 | $34,462 | 1 | $2 | $34,462 |
| keyed 120b (June) | NQ | 0.02 | 1 | $2 | $357,530 | 1 | $2 | $357,530 |
| AutoStrategy99_Enhanced | NQ | 0.18 | 1 | $2 | $33,397 | 1 | $2 | $33,397 |
| keyed 130 | ES | 0.14 | 1 | $1 | $24,126 | 2 | $2 | $48,248 |
| Strategy42_B_Enhanced | ES | 0.19 | 1 | $2 | $25,343 | 1 | $2 | $25,343 |
| Strategy67min17 | NQ | 0.24 | 1 | $1 | $18,519 | 1 | $1 | $18,519 |
| Strategy0_B_Enhanced | NQ | 0.17 | 1 | $1 | $21,289 | 1 | $1 | $21,289 |
| Strategy53 | ES | 0.05 | 1 | $1 | $64,383 | 1 | $1 | $64,383 |
| Strategy67min15 | NQ | 0.19 | 1 | $1 | $18,359 | 1 | $1 | $18,359 |
| Strategy0 | ES | 0.16 | 1 | $0 | $6,339 | 4 | $1 | $25,328 |
| Strategy47_A_Enhanced | NQ | 0.03 | 1 | $1 | $67,005 | 1 | $1 | $67,005 |
| Strategy63f | ES | 0.13 | 1 | $1 | $18,166 | 1 | $1 | $18,166 |
| Strategy78c1unlocked | ES | 0.19 | 1 | $1 | $10,367 | 1 | $1 | $10,367 |
| Strategy67min14 | NQ | 0.05 | 1 | $1 | $32,083 | 1 | $1 | $32,083 |
| keyed 112 | NQ | 0.02 | 1 | $1 | $97,615 | 1 | $1 | $97,615 |
| Strategy78scalper2 | ES | 0.12 | 1 | $0 | $11,879 | 1 | $0 | $11,879 |
| Strategy104_Enhanced | ES | 0.10 | 1 | $0 | $14,933 | 1 | $0 | $14,933 |
| Strategy50c1rev | NQ | 0.01 | 1 | $0 | $110,652 | 1 | $0 | $110,652 |
| Strategy63a | ES | 0.13 | 1 | $0 | $7,009 | 1 | $0 | $7,009 |
| Strategy50c1rev | ES | 0.01 | 1 | $0 | $58,917 | 1 | $0 | $58,917 |
| Strategy104_Enhanced | NQ | 0.01 | 1 | $0 | $70,832 | 1 | $0 | $70,832 |

## MNQ and MES

| Size rule | Class-markets | Sum of the single capitals | Book: net a day | Sharpe | Before 2024: net a day (Sharpe) | Since 2024: net a day (Sharpe) | Book: capital at 0.5% a day | Largest drawdown | Mean (largest) correlation of days | Most contracts at one moment, long plus short (largest net, at its own moment) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 90% of the Sharpe ratio kept | 286 | $136,475,579 | $21,852 | 0.73 | $12,073 (0.54) | $37,714 (0.97) | $94,580,747 | $13,042,942 | 0.05 (0.95) | MNQ 1126 (net 1110), MES 1098 (net 1029) |
| two thirds kept | 286 | $275,447,679 | $42,298 | 1.01 | $15,504 (0.55) | $85,753 (1.49) | $133,160,770 | $14,504,151 | 0.05 (0.95) | MNQ 2743 (net 2566), MES 2082 (net 2030) |
| within the participation limit, each class-market at the smaller of its limit size and its most profitable size | 33 | $863,996 | $95 | 0.87 | −$8 (-0.10) | $263 (1.78) | $348,778 | $36,728 | 0.06 (0.58) | MNQ 5 (net 5), MES 26 (net 26) |
| two thirds kept, cut to the participation limit | 33 | $759,413 | $92 | 0.98 | $1 (0.01) | $240 (1.89) | $298,548 | $27,489 | 0.06 (0.58) | MNQ 5 (net 5), MES 22 (net 22) |
| within the participation limit, the best tested candidate of each class and market for that size | 57 | $1,307,675 | $149 | 1.15 | $9 (0.09) | $378 (2.17) | $411,698 | $45,625 | 0.04 (0.81) | MNQ 10 (net 9), MES 34 (net 32) |

The last row takes, for every class and market, the candidate of the final comparison that nets most a day at the smaller of the limit's size and its most profitable size (named on the class's page with its settings): (for 4 of the 57 positions the delivered version itself does not pay at one contract) keyed 115 MNQ `s2c` (delivered: `s1c`) 1 contract, $25 a day; Strategy3_C_Enhanced MES `s1b` (delivered: `s2`) 3 contracts, $19 a day; Strategy42_A_Enhanced MES `s1h` (delivered: `s2`) 6 contracts, $14 a day; keyed 115 MES `s1c` 5 contracts, $13 a day; Strategy3_A_Enhanced MES `s1h` 3 contracts, $12 a day; Strategy3_B_Enhanced MES `s2` 1 contract, $11 a day; keyed 159 MNQ `s2c` 2 contracts, $9 a day; Strategy3_D_Enhanced MES `s1h` 1 contract, $9 a day; Strategy40 MES `s2` 1 contract, $6 a day; Strategy100 MES `s2` 2 contracts, $6 a day; Strategy15c_Enhanced MES `s1h` (delivered: `s2`) 2 contracts, $5 a day; Strategy1_Enhanced MES `s1b` (delivered: `s1`) 1 contract, $5 a day; AutoStrategy67 MNQ `reference` (delivered: `s1b`) 1 contract, $5 a day; Strategy9_Enhanced MES `s1b` 1 contract, $4 a day; and 43 smaller ones.

The micro contracts start later than the minis: the table counts a day before a market's first data, and a day its data lack, as no result. On the days both micro markets have data (from 2021-12-01):

| Size rule | Days | Net a day | Sharpe | Capital at 0.5% a day |
|---|---:|---:|---:|---:|
| 90% of the Sharpe ratio kept | 1,274 | $23,734 | 0.68 | $111,596,057 |
| two thirds kept | 1,274 | $53,693 | 1.07 | $158,640,304 |

| Strategy | Market | Sharpe at one contract | Size (90%) | Net a day | Capital | Size (two thirds) | Net a day | Capital |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy25 | MNQ | 0.60 | 150+ | $10,831 | $63,002,205 | 150+ | $10,831 | $63,002,205 |
| Strategy25 | MES | 0.61 | 150+ | $6,231 | $35,755,708 | 150+ | $6,231 | $35,755,708 |
| AutoStrategy83 | MNQ | 0.92 | 33 | $995 | $3,814,023 | 150+ | $3,800 | $17,203,721 |
| Strategy40rev | MNQ | 1.01 | 24 | $541 | $1,893,888 | 150+ | $2,682 | $11,848,335 |
| AutoStrategy83 | MES | 0.74 | 24 | $482 | $2,298,946 | 150+ | $2,356 | $14,223,884 |
| Strategy39_Enhanced | MES | 1.22 | 30 | $284 | $821,249 | 150+ | $1,173 | $4,075,468 |
| Strategy95 | MNQ | 0.96 | 19 | $178 | $654,083 | 150+ | $1,038 | $5,144,211 |
| Strategy39 | MES | 1.03 | 26 | $225 | $773,420 | 150+ | $1,026 | $4,391,540 |
| AutoStrategy77 | MNQ | 1.02 | 15 | $164 | $563,418 | 118 | $948 | $4,415,462 |
| AutoStrategy55 | MNQ | 0.76 | 15 | $148 | $687,934 | 113 | $822 | $5,170,794 |
| AutoStrategy77 | MES | 1.39 | 16 | $143 | $360,107 | 124 | $814 | $2,777,352 |
| Strategy83b | MNQ | 1.09 | 19 | $112 | $360,591 | 149 | $645 | $2,811,867 |
| Strategy96NQ | MNQ | 0.59 | 150+ | $606 | $3,373,855 | 150+ | $606 | $3,373,855 |
| Strategy40 | MNQ | 0.95 | 14 | $119 | $444,128 | 95 | $583 | $2,924,883 |
| AIStrategy9LongandShort | MNQ | 0.94 | 6 | $109 | $406,293 | 37 | $496 | $2,503,105 |
| Strategy39 | MNQ | 0.62 | 13 | $88 | $501,015 | 98 | $488 | $3,760,273 |
| Strategy41a | MNQ | 0.65 | 13 | $80 | $433,333 | 95 | $435 | $3,180,144 |
| Strategy40rev | MES | 0.71 | 9 | $83 | $413,426 | 62 | $423 | $2,847,255 |
| Strategy95 | MES | 0.83 | 12 | $71 | $298,758 | 92 | $399 | $2,282,708 |
| Strategy61b | MES | 1.13 | 10 | $73 | $226,370 | 69 | $372 | $1,560,798 |
| Strategy6 | MNQ | 1.26 | 3 | $90 | $247,391 | 16 | $350 | $1,322,735 |
| Strategy61b | MNQ | 0.87 | 7 | $68 | $274,566 | 44 | $319 | $1,728,833 |
| Strategy43 | MNQ | 1.09 | 4 | $69 | $218,440 | 25 | $313 | $1,367,310 |
| Strategy3_B_Enhanced | MNQ | 1.38 | 3 | $77 | $193,028 | 15 | $285 | $968,359 |
| Strategy9_Enhanced | MNQ | 1.23 | 4 | $61 | $171,003 | 25 | $279 | $1,071,679 |
| AutoStrategy55 | MES | 0.65 | 11 | $51 | $274,123 | 81 | $277 | $2,013,065 |
| Strategy50c1 | MES | 0.83 | 14 | $48 | $203,422 | 104 | $261 | $1,493,812 |
| Strategy26 | MNQ | 0.90 | 5 | $55 | $213,060 | 32 | $260 | $1,366,028 |
| AutoStrategy93 | MNQ | 1.17 | 4 | $49 | $146,287 | 25 | $229 | $922,158 |
| Strategy83b | MES | 0.81 | 14 | $37 | $162,242 | 107 | $210 | $1,229,441 |
| Strategy61a | MNQ | 0.57 | 38 | $62 | $379,476 | 150+ | $208 | $1,482,049 |
| Strategy59 | MNQ | 0.84 | 6 | $43 | $180,063 | 39 | $207 | $1,169,757 |
| Strategy26 | MES | 0.98 | 6 | $44 | $156,795 | 35 | $189 | $915,005 |
| Strategy46c | MNQ | 1.01 | 21 | $37 | $128,757 | 148 | $189 | $889,221 |
| Strategy39_Enhanced | MNQ | 0.45 | 8 | $38 | $297,211 | 53 | $187 | $1,961,747 |
| Strategy66a | MNQ | 0.76 | 6 | $43 | $199,493 | 35 | $186 | $1,165,811 |
| Strategy24 | MES | 0.99 | 5 | $38 | $134,312 | 30 | $169 | $806,184 |
| Strategy15c_Enhanced | MES | 0.70 | 9 | $34 | $172,223 | 60 | $168 | $1,143,334 |
| AutoStrategy98 | MNQ | 1.03 | 6 | $37 | $125,744 | 36 | $165 | $753,364 |
| Strategy66a | MES | 0.78 | 7 | $34 | $152,919 | 44 | $157 | $959,341 |
| Strategy40 | MES | 0.86 | 7 | $38 | $155,212 | 39 | $151 | $831,755 |
| AutoStrategy | MNQ | 0.64 | 4 | $37 | $201,981 | 22 | $149 | $1,111,431 |
| AIStrategy9LongandShort | MES | 0.80 | 4 | $38 | $167,421 | 21 | $149 | $878,905 |
| AutoStrategy | MES | 0.72 | 5 | $33 | $161,686 | 30 | $148 | $969,933 |
| Strategy32 | MNQ | 0.65 | 5 | $36 | $191,994 | 28 | $148 | $1,073,220 |
| Strategy50c1 | MNQ | 0.67 | 7 | $29 | $150,548 | 48 | $145 | $1,028,403 |
| AutoStrategy101 | MNQ | 0.87 | 3 | $37 | $144,561 | 16 | $142 | $771,085 |
| Strategy14 | MNQ | 0.87 | 2 | $36 | $139,482 | 11 | $141 | $770,289 |
| Strategy1 | MNQ | 0.89 | 3 | $46 | $181,292 | 12 | $139 | $727,927 |
| Strategy63c | MES | 1.52 | 14 | $22 | $50,377 | 118 | $137 | $428,609 |
| Strategy51 | MNQ | 0.69 | 6 | $29 | $145,331 | 38 | $134 | $918,414 |
| Claude37 | MES | 0.69 | 10 | $25 | $129,339 | 66 | $125 | $854,387 |
| AutoStrategy93 | MES | 1.05 | 5 | $29 | $97,421 | 28 | $121 | $544,113 |
| keyed 4 Enhanced | MNQ | 0.66 | 5 | $29 | $155,694 | 28 | $121 | $872,377 |
| Strategy66b | MNQ | 0.75 | 2 | $36 | $162,247 | 9 | $118 | $731,252 |
| Strategy2 | MNQ | 0.77 | 3 | $26 | $116,658 | 18 | $114 | $701,654 |
| Strategy5 | MNQ | 0.74 | 5 | $23 | $109,901 | 33 | $114 | $725,951 |
| Strategy49_A_Enhanced | MNQ | 0.78 | 8 | $23 | $106,234 | 52 | $112 | $686,737 |
| Strategy11 | MNQ | 0.82 | 2 | $34 | $142,421 | 9 | $111 | $643,368 |
| Strategy45 | MES | 0.99 | 8 | $23 | $82,875 | 51 | $109 | $526,214 |
| Strategy60 | MNQ | 1.11 | 2 | $40 | $122,829 | 7 | $102 | $431,026 |
| Strategy62 | MNQ | 0.71 | 5 | $21 | $103,541 | 32 | $99 | $660,815 |
| AutoStrategy81 | MNQ | 0.54 | 2 | $50 | $328,133 | 5 | $98 | $820,308 |
| Strategy82 | MNQ | 1.08 | 5 | $25 | $81,426 | 26 | $97 | $422,046 |
| Strategy61a | MES | 0.53 | 21 | $16 | $106,891 | 150+ | $86 | $753,087 |
| Strategy105TheCat | MNQ | 0.58 | 7 | $21 | $124,253 | 150+ | $83 | $629,816 |
| Strategy732019to2020 | MNQ | 0.87 | 5 | $18 | $74,227 | 30 | $82 | $447,202 |
| AutoStrategy33 | MES | 0.59 | 3 | $19 | $111,742 | 17 | $80 | $632,989 |
| Strategy63c | MNQ | 1.01 | 8 | $16 | $54,375 | 53 | $77 | $365,359 |
| Strategy46 | MNQ | 0.61 | 3 | $18 | $99,287 | 18 | $77 | $595,398 |
| Strategy50 | MNQ | 0.56 | 3 | $17 | $103,744 | 18 | $74 | $621,803 |
| Strategy49_A_Enhanced | MES | 0.68 | 9 | $15 | $77,161 | 60 | $73 | $510,814 |
| Strategy42 | MES | 0.81 | 3 | $17 | $70,879 | 18 | $73 | $427,305 |
| Strategy50a1 | MNQ | 0.54 | 4 | $19 | $126,389 | 20 | $72 | $630,846 |
| Strategy3_B_Enhanced | MES | 0.91 | 2 | $21 | $79,784 | 9 | $70 | $359,983 |
| keyed 115 | MNQ | 1.00 | 2 | $27 | $94,184 | 7 | $70 | $330,762 |
| Strategy3_D_Enhanced | MNQ | 0.84 | 1 | $20 | $76,426 | 5 | $69 | $384,103 |
| Strategy50i | MNQ | 0.59 | 6 | $14 | $83,248 | 40 | $69 | $549,985 |
| Strategy77c_B_Enhanced | MNQ | 0.69 | 2 | $23 | $112,134 | 8 | $68 | $450,456 |
| Strategy51 | MES | 0.76 | 5 | $15 | $68,134 | 31 | $68 | $421,334 |
| AutoStrategy97 | MNQ | 0.31 | 1 | $42 | $427,826 | 2 | $66 | $855,643 |
| AutoStrategy98 | MES | 0.87 | 5 | $15 | $59,515 | 29 | $63 | $345,763 |
| Strategy732023to2024v3 | MNQ | 0.19 | 1 | $39 | $663,078 | 2 | $62 | $1,329,331 |
| Strategy732023to2024v3 | MES | 0.30 | 1 | $38 | $392,883 | 2 | $60 | $788,347 |
| Strategy1_Enhanced | MNQ | 0.64 | 2 | $15 | $79,338 | 11 | $60 | $435,629 |
| AutoStrategy92 | MES | 0.45 | 1 | $27 | $193,087 | 3 | $60 | $579,192 |
| Strategy30 | MES | 0.64 | 4 | $15 | $83,115 | 21 | $59 | $436,139 |
| Strategy50a1 | MES | 0.63 | 4 | $14 | $73,996 | 24 | $59 | $442,814 |
| Strategy84filter | MNQ | 0.75 | 2 | $14 | $65,015 | 11 | $58 | $357,977 |
| Claude37 | MNQ | 0.55 | 4 | $13 | $81,566 | 24 | $57 | $492,820 |
| AutoStrategy92 | MNQ | 0.31 | 1 | $35 | $364,233 | 2 | $56 | $728,654 |
| Strategy2v2 | MNQ | 0.71 | 3 | $14 | $68,438 | 16 | $55 | $366,139 |
| Strategy42_A_Enhanced | MES | 0.76 | 6 | $13 | $59,808 | 34 | $54 | $339,380 |
| AutoStrategy72 | MNQ | 0.50 | 2 | $12 | $83,566 | 12 | $53 | $503,839 |
| Strategy52aRevised | MNQ | 0.75 | 3 | $13 | $58,612 | 17 | $53 | $331,711 |
| Strategy13 | MNQ | 0.62 | 1 | $15 | $76,276 | 5 | $52 | $383,040 |
| Strategy46e | MNQ | 0.52 | 3 | $14 | $92,810 | 15 | $51 | $463,582 |
| Strategy6_B_Enhanced | MNQ | 0.68 | 2 | $19 | $95,445 | 7 | $50 | $334,603 |
| Strategy49 | MNQ | 0.66 | 3 | $15 | $81,070 | 13 | $49 | $350,922 |
| Strategy69 | MNQ | 0.69 | 3 | $13 | $63,286 | 15 | $46 | $315,924 |
| Strategy5 | MES | 0.62 | 4 | $10 | $58,450 | 24 | $46 | $350,293 |
| keyed 120a (June) | MNQ | 0.55 | 2 | $20 | $124,477 | 6 | $44 | $373,723 |
| Strategy44_Enhanced | MNQ | 0.69 | 3 | $12 | $59,088 | 15 | $44 | $295,489 |
| CHAuthorityVWAP_Simple_Fixed | MNQ | 0.79 | 3 | $13 | $59,525 | 13 | $43 | $257,015 |
| Strategy56 | MES | 0.91 | 3 | $15 | $58,075 | 11 | $42 | $213,119 |
| AutoStrategy90 | MNQ | 0.27 | 1 | $27 | $315,055 | 2 | $42 | $630,243 |
| Strategy24 | MNQ | 0.43 | 2 | $12 | $97,596 | 9 | $41 | $439,304 |
| AutoStrategy33 | MNQ | 0.35 | 2 | $13 | $129,296 | 8 | $38 | $517,481 |
| keyed 210A | MNQ | 0.69 | 2 | $16 | $82,214 | 6 | $38 | $246,974 |
| keyed 120a (June) | MES | 0.61 | 2 | $13 | $73,405 | 8 | $38 | $293,909 |
| AutoStrategy88 | MNQ | 0.45 | 1 | $11 | $74,209 | 5 | $36 | $370,946 |
| Strategy47 | MES | 1.27 | 4 | $9 | $25,040 | 22 | $36 | $133,431 |
| keyed 210B | MNQ | 0.61 | 1 | $10 | $53,348 | 5 | $35 | $267,534 |
| Strategy15c_Enhanced | MNQ | 0.37 | 3 | $9 | $87,877 | 15 | $34 | $438,914 |
| Strategy8 | MNQ | 0.54 | 1 | $16 | $93,013 | 3 | $34 | $279,157 |
| AutoStrategy63 | MNQ | 0.51 | 4 | $8 | $55,351 | 22 | $33 | $303,558 |
| Strategy31 | MNQ | 0.75 | 1 | $15 | $61,720 | 3 | $32 | $185,565 |
| Strategy42_A_Enhanced | MNQ | 0.52 | 3 | $8 | $53,829 | 16 | $32 | $287,401 |
| AutoStrategy94 | MNQ | 0.20 | 1 | $21 | $343,077 | 2 | $30 | $686,330 |
| AutoStrategy101 | MES | 0.55 | 2 | $10 | $61,229 | 8 | $29 | $244,616 |
| Strategy1_Enhanced | MES | 0.51 | 2 | $9 | $57,356 | 9 | $28 | $257,806 |
| Strategy42 | MNQ | 0.46 | 2 | $10 | $76,605 | 7 | $27 | $268,323 |
| Strategy3 | MNQ | 0.61 | 1 | $17 | $89,179 | 2 | $27 | $178,690 |
| Strategy9 | MES | 0.72 | 1 | $8 | $35,180 | 5 | $27 | $176,479 |
| Strategy50d | MES | 0.78 | 3 | $6 | $25,982 | 18 | $26 | $155,845 |
| Strategy52aRevised | MES | 0.80 | 3 | $7 | $30,072 | 15 | $25 | $149,655 |
| Strategy30 | MNQ | 0.38 | 2 | $8 | $70,836 | 9 | $25 | $318,836 |
| AutoStrategy81 | MES | 0.32 | 1 | $11 | $110,632 | 3 | $25 | $331,758 |
| Strategy3_C_Enhanced | MNQ | 0.60 | 1 | $12 | $61,177 | 3 | $25 | $184,337 |
| Strategy60 | MES | 0.71 | 1 | $8 | $37,840 | 4 | $25 | $151,629 |
| Strategy94v3 | MNQ | 0.64 | 1 | $8 | $40,247 | 4 | $24 | $162,136 |
| Strategy28 | MNQ | 0.37 | 1 | $7 | $57,867 | 5 | $24 | $289,418 |
| Strategy54_Enhanced | MNQ | 0.73 | 4 | $6 | $30,881 | 19 | $23 | $146,397 |
| keyed 1 Enhanced | MNQ | 0.61 | 2 | $10 | $55,012 | 6 | $22 | $165,040 |
| Strategy57 | MNQ | 0.64 | 2 | $6 | $31,502 | 10 | $22 | $157,319 |
| Strategy41a | MES | 0.27 | 3 | $6 | $75,460 | 14 | $20 | $352,975 |
| Strategy9_Enhanced | MES | 0.49 | 2 | $8 | $55,798 | 7 | $20 | $195,690 |
| AutoStrategy78 | MNQ | 0.38 | 1 | $7 | $59,276 | 4 | $20 | $237,465 |
| Strategy3_D_Enhanced | MES | 0.62 | 1 | $9 | $45,681 | 3 | $20 | $137,402 |
| Strategy50d | MNQ | 0.51 | 2 | $5 | $30,490 | 11 | $18 | $167,729 |
| keyed 134 | MNQ | 0.52 | 2 | $7 | $44,935 | 7 | $18 | $157,326 |
| Strategy32 | MES | 0.43 | 2 | $5 | $38,708 | 10 | $18 | $193,537 |
| Strategy12 | MNQ | 0.43 | 1 | $12 | $88,926 | 2 | $17 | $178,226 |
| Strategy61d | MES | 0.44 | 4 | $5 | $36,487 | 20 | $17 | $181,995 |
| AutoStrategy78 | MES | 0.44 | 1 | $5 | $36,551 | 5 | $17 | $183,168 |
| keyed 159 | MNQ | 0.67 | 1 | $5 | $24,249 | 5 | $17 | $120,696 |
| Strategy59 | MES | 0.36 | 2 | $4 | $37,896 | 11 | $16 | $208,411 |
| Strategy90 | MES | 0.33 | 8 | $3 | $32,594 | 55 | $16 | $227,563 |
| keyed 3 Enhanced (July) | MNQ | 0.37 | 1 | $7 | $62,284 | 3 | $16 | $187,065 |
| Strategy100 | MES | 0.62 | 2 | $6 | $33,108 | 7 | $15 | $116,110 |
| CHAuthorityVWAP_Simple_Fixed | MES | 0.59 | 2 | $4 | $23,835 | 10 | $15 | $118,715 |
| Strategy45 | MNQ | 0.32 | 2 | $5 | $48,826 | 9 | $15 | $219,768 |
| AutoStrategy97 | MES | 0.19 | 1 | $15 | $254,304 | 1 | $15 | $254,304 |
| Strategy77c_A_Enhanced | MNQ | 0.54 | 2 | $7 | $49,180 | 5 | $15 | $123,166 |
| Strategy3_A_Enhanced | MES | 0.60 | 1 | $5 | $25,561 | 4 | $14 | $102,442 |
| Strategy56c | MNQ | 0.58 | 1 | $7 | $35,979 | 3 | $14 | $108,033 |
| keyed 4 Enhanced | MES | 0.35 | 2 | $4 | $37,844 | 9 | $13 | $170,493 |
| AIStrategy6ShortandLong | MNQ | 0.55 | 1 | $8 | $47,799 | 2 | $13 | $95,325 |
| AutoStrategy72 | MES | 0.33 | 2 | $5 | $51,943 | 7 | $13 | $181,917 |
| Strategy64c | MNQ | 0.54 | 2 | $4 | $26,528 | 8 | $12 | $105,969 |
| Strategy50 | MES | 0.36 | 2 | $4 | $39,295 | 8 | $12 | $157,120 |
| Strategy84filter | MES | 0.50 | 2 | $5 | $37,997 | 6 | $12 | $114,023 |
| Strategy2 | MES | 0.36 | 2 | $5 | $49,366 | 6 | $12 | $148,131 |
| Manus | MNQ | 0.58 | 2 | $6 | $35,631 | 5 | $12 | $89,162 |
| Strategy5_A_Enhanced | MES | 0.83 | 3 | $3 | $11,474 | 17 | $11 | $64,793 |
| Strategy9 | MNQ | 0.38 | 1 | $7 | $60,881 | 2 | $11 | $121,948 |
| Strategy60a | MNQ | 0.46 | 1 | $7 | $51,007 | 2 | $11 | $102,058 |
| Strategy3_A_Enhanced | MNQ | 0.44 | 1 | $6 | $39,391 | 3 | $11 | $118,374 |
| Strategy61d | MNQ | 0.28 | 2 | $3 | $33,750 | 11 | $11 | $185,904 |
| Strategy6 | MES | 0.33 | 1 | $5 | $49,728 | 3 | $11 | $149,274 |
| Strategy7202122 | MES | 0.38 | 1 | $5 | $42,648 | 3 | $11 | $127,996 |
| keyed 115 | MES | 0.57 | 1 | $5 | $26,991 | 3 | $11 | $81,137 |
| keyed 120a Enhanced (July) | MNQ | 0.28 | 1 | $5 | $56,279 | 3 | $11 | $168,904 |
| Strategy100 | MNQ | 0.44 | 1 | $4 | $27,158 | 4 | $11 | $108,878 |
| Strategy87 | MNQ | 0.59 | 3 | $3 | $14,502 | 17 | $10 | $81,957 |
| Strategy29 | MNQ | 0.25 | 1 | $5 | $63,276 | 3 | $10 | $189,987 |
| Strategy6_A_Enhanced | MNQ | 0.49 | 1 | $3 | $19,019 | 5 | $10 | $95,094 |
| AutoStrategy47 | MNQ | 0.14 | 1 | $7 | $162,730 | 2 | $10 | $325,706 |
| Strategy77c_B_Enhanced | MES | 0.34 | 1 | $4 | $33,735 | 4 | $10 | $135,300 |
| Strategy3_C_Enhanced | MES | 0.51 | 1 | $6 | $37,232 | 2 | $10 | $74,641 |
| Strategy10 | MNQ | 0.38 | 1 | $6 | $51,651 | 2 | $9 | $103,360 |
| Strategy94v3 | MES | 0.46 | 1 | $3 | $21,359 | 4 | $9 | $86,033 |
| Strategy50f1 | MES | 0.77 | 2 | $3 | $12,997 | 8 | $9 | $51,696 |
| keyed 5 Enhanced | MES | 0.50 | 1 | $3 | $18,136 | 4 | $8 | $72,554 |
| Strategy53 | MNQ | 0.73 | 1 | $3 | $11,921 | 4 | $8 | $48,066 |
| Strategy108v2_B_Enhanced | MES | 0.62 | 150+ | $8 | $40,832 | 150+ | $8 | $40,832 |
| AutoStrategy67 | MNQ | 0.35 | 1 | $5 | $44,778 | 2 | $8 | $89,595 |
| Strategy56 | MNQ | 0.36 | 1 | $3 | $28,786 | 3 | $7 | $86,398 |
| AutoStrategy90 | MES | 0.15 | 1 | $7 | $153,724 | 1 | $7 | $153,724 |
| Strategy29 | MES | 0.27 | 1 | $3 | $38,561 | 3 | $7 | $115,768 |
| keyed 3 Enhanced (July) | MES | 0.28 | 1 | $3 | $37,906 | 3 | $7 | $113,819 |
| Strategy50f1 | MNQ | 0.58 | 1 | $2 | $9,853 | 5 | $6 | $49,022 |
| AutoStrategy94 | MES | 0.09 | 1 | $6 | $206,768 | 1 | $6 | $206,768 |
| Strategy90 | MNQ | 0.23 | 2 | $3 | $39,861 | 6 | $6 | $119,601 |
| Strategy49 | MES | 0.33 | 1 | $2 | $16,467 | 5 | $6 | $82,437 |
| Strategy43 | MES | 0.25 | 1 | $3 | $33,277 | 3 | $6 | $99,917 |
| AutoStrategy76 | MNQ | 0.21 | 1 | $4 | $54,620 | 2 | $6 | $109,380 |
| Strategy63g | MES | 0.89 | 4 | $2 | $9,813 | 12 | $6 | $29,372 |
| AutoStrategy76 | MES | 0.24 | 1 | $3 | $34,834 | 3 | $5 | $104,698 |
| AutoStrategy67 | MES | 0.38 | 1 | $3 | $27,128 | 2 | $5 | $54,319 |
| AutoStrategy47 | MES | 0.08 | 1 | $3 | $125,396 | 2 | $5 | $250,839 |
| Strategy41 | MES | 0.70 | 2 | $2 | $11,884 | 5 | $4 | $29,884 |
| Strategy79 | MNQ | 0.14 | 1 | $4 | $94,539 | 1 | $4 | $94,539 |
| Strategy106_A_Enhanced | MNQ | 0.19 | 1 | $4 | $59,614 | 1 | $4 | $59,614 |
| Strategy69a | MNQ | 0.30 | 1 | $2 | $16,267 | 3 | $3 | $48,767 |
| Strategy36 | MNQ | 0.31 | 2 | $3 | $36,432 | 2 | $3 | $36,432 |
| Strategy60a | MES | 0.32 | 1 | $3 | $32,643 | 1 | $3 | $32,643 |
| Strategy14_A_Enhanced | MNQ | 0.51 | 1 | $1 | $8,364 | 3 | $3 | $25,070 |
| Strategy14_B_Enhanced | MNQ | 0.33 | 1 | $1 | $12,266 | 3 | $3 | $36,807 |
| Strategy6_B_Enhanced | MES | 0.22 | 1 | $2 | $27,712 | 2 | $3 | $55,461 |
| Strategy62 | MES | 0.16 | 2 | $1 | $28,099 | 6 | $3 | $84,327 |
| AutoStrategy88 | MES | 0.14 | 1 | $2 | $43,316 | 2 | $3 | $86,624 |
| Manus | MES | 0.33 | 1 | $1 | $11,307 | 3 | $3 | $33,940 |
| Strategy8 | MES | 0.15 | 1 | $3 | $54,649 | 1 | $3 | $54,649 |
| Strategy63e | MNQ | 0.55 | 2 | $1 | $7,079 | 6 | $2 | $21,190 |
| Strategy23 | MES | 0.20 | 1 | $1 | $23,489 | 2 | $2 | $47,043 |
| Strategy14_A_Enhanced | MES | 0.66 | 1 | $1 | $4,316 | 4 | $2 | $17,192 |
| Strategy5_A_Enhanced | MNQ | 0.29 | 1 | $1 | $7,564 | 5 | $2 | $37,797 |
| Strategy0_A_Enhanced | MNQ | 0.37 | 2 | $1 | $10,967 | 5 | $2 | $27,523 |
| Strategy11 | MES | 0.17 | 1 | $2 | $40,791 | 1 | $2 | $40,791 |
| keyed 120b (June) | MES | 0.20 | 1 | $1 | $21,890 | 2 | $2 | $43,792 |
| Strategy63g | MNQ | 0.28 | 2 | $1 | $11,506 | 6 | $2 | $34,568 |
| Strategy14_B_Enhanced | MES | 0.34 | 1 | $1 | $8,360 | 3 | $2 | $25,052 |
| GROK3 | MNQ | 0.51 | 1 | $1 | $4,165 | 4 | $2 | $16,758 |
| Strategy62a | MNQ | 0.28 | 1 | $1 | $7,653 | 4 | $2 | $30,890 |
| Strategy46 | MES | 0.10 | 1 | $1 | $17,968 | 5 | $2 | $89,840 |
| keyed 130 | MNQ | 0.44 | 1 | $1 | $4,790 | 4 | $2 | $19,136 |
| Strategy36 | MES | 0.37 | 1 | $2 | $14,074 | 1 | $2 | $14,074 |
| Strategy13 | MES | 0.11 | 1 | $2 | $45,452 | 1 | $2 | $45,452 |
| Strategy50g1 | MES | 0.24 | 1 | $1 | $7,302 | 4 | $2 | $29,259 |
| Strategy63h | MES | 0.22 | 3 | $1 | $8,639 | 11 | $2 | $31,740 |
| Strategy77c_A_Enhanced | MES | 0.18 | 1 | $1 | $17,105 | 2 | $1 | $34,238 |
| Strategy57 | MES | 0.26 | 1 | $1 | $8,195 | 3 | $1 | $24,568 |
| Strategy44_Enhanced | MES | 0.21 | 1 | $1 | $9,925 | 3 | $1 | $29,802 |
| Strategy82 | MES | 0.23 | 1 | $1 | $8,784 | 3 | $1 | $26,350 |
| Strategy54_Enhanced | MES | 0.29 | 1 | $0 | $4,258 | 5 | $1 | $21,332 |
| Strategy87 | MES | 0.28 | 2 | $1 | $7,053 | 6 | $1 | $21,170 |
| AutoStrategy99_Enhanced | MES | 0.35 | 10 | $0 | $2,762 | 63 | $1 | $16,475 |
| Strategy47_C_Enhanced | MES | 0.38 | 1 | $1 | $4,698 | 3 | $1 | $14,060 |
| keyed 131 | MNQ | 0.26 | 1 | $1 | $14,616 | 1 | $1 | $14,616 |
| Strategy62a | MES | 0.35 | 1 | $0 | $3,582 | 4 | $1 | $14,307 |
| Strategy14 | MES | 0.08 | 1 | $1 | $41,048 | 1 | $1 | $41,048 |
| keyed 120a Enhanced (July) | MES | 0.10 | 1 | $1 | $33,752 | 1 | $1 | $33,752 |
| Strategy63a | MNQ | 1.79 | 1 | $0 | $641 | 4 | $1 | $2,522 |
| Strategy6_A_Enhanced | MES | 0.23 | 1 | $1 | $9,653 | 2 | $1 | $19,309 |
| AutoStrategy79 | MNQ | 0.07 | 1 | $1 | $44,401 | 1 | $1 | $44,401 |
| Strategy66b | MES | 0.06 | 1 | $1 | $47,634 | 1 | $1 | $47,634 |
| Strategy50i | MES | 0.14 | 1 | $0 | $7,283 | 4 | $1 | $29,092 |
| Strategy41 | MNQ | 0.18 | 1 | $1 | $9,973 | 2 | $1 | $19,990 |
| keyed 2 Enhanced | MNQ | 0.26 | 1 | $1 | $6,203 | 2 | $1 | $12,433 |
| keyed 1 Enhanced | MES | 0.17 | 1 | $1 | $14,657 | 1 | $1 | $14,657 |
| Strategy94_Enhanced | MNQ | 0.39 | 1 | $0 | $3,061 | 3 | $1 | $9,278 |
| Strategy94 | MNQ | 0.36 | 1 | $1 | $4,657 | 2 | $1 | $9,326 |
| Strategy7202122 | MNQ | 0.03 | 1 | $1 | $70,569 | 1 | $1 | $70,569 |
| Stddev | MNQ | 0.49 | 1 | $0 | $3,096 | 2 | $1 | $6,181 |
| Strategy69v2 | MNQ | 0.47 | 1 | $0 | $2,965 | 2 | $1 | $5,925 |
| Strategy41_Enhanced | MNQ | 0.47 | 1 | $0 | $2,655 | 2 | $1 | $5,298 |
| Strategy63h | MNQ | 0.92 | 1 | $0 | $869 | 3 | $1 | $2,582 |
| AutoStrategy79 | MES | 0.06 | 1 | $1 | $25,238 | 1 | $1 | $25,238 |
| Strategy63b | MES | 1.03 | 1 | $0 | $554 | 3 | $0 | $1,626 |
| keyed 2 Enhanced | MES | 0.26 | 1 | $0 | $2,975 | 2 | $0 | $5,969 |
| keyed 134 | MES | 0.09 | 1 | $0 | $11,711 | 1 | $0 | $11,711 |
| Strategy64b | MES | 0.15 | 1 | $0 | $3,959 | 2 | $0 | $7,928 |
| Strategy47 | MNQ | 0.07 | 1 | $0 | $13,084 | 1 | $0 | $13,084 |
| Strategy69 | MES | 0.10 | 1 | $0 | $9,555 | 1 | $0 | $9,555 |
| Strategy50g1 | MNQ | 0.06 | 1 | $0 | $14,011 | 1 | $0 | $14,011 |
| Strategy94 | MES | 0.36 | 1 | $0 | $2,107 | 1 | $0 | $2,107 |
| Strategy48c | MNQ | 0.10 | 1 | $0 | $7,259 | 1 | $0 | $7,259 |
| CHAuthorityVWAP_Touch | MNQ | 0.14 | 1 | $0 | $4,613 | 1 | $0 | $4,613 |
| Strategy69a | MES | 0.06 | 1 | $0 | $8,774 | 1 | $0 | $8,774 |
| keyed 112 | MES | 0.07 | 1 | $0 | $5,487 | 1 | $0 | $5,487 |
| Strategy63d | MNQ | 0.16 | 1 | $0 | $2,337 | 1 | $0 | $2,337 |
| keyed 120c (June) | MES | 0.01 | 1 | $0 | $33,148 | 1 | $0 | $33,148 |
| Strategy78scalper2 | MES | 0.37 | 1 | $0 | $709 | 1 | $0 | $709 |
| Strategy42_B_Enhanced | MNQ | 0.06 | 1 | $0 | $4,622 | 1 | $0 | $4,622 |
| Strategy42_B_Enhanced | MES | 0.14 | 1 | $0 | $1,898 | 1 | $0 | $1,898 |
| Strategy0_A_Enhanced | MES | 0.08 | 1 | $0 | $3,177 | 1 | $0 | $3,177 |
| Strategy63f | MNQ | 0.07 | 1 | $0 | $3,521 | 1 | $0 | $3,521 |
| Strategy67min16 | MNQ | 0.15 | 1 | $0 | $1,238 | 1 | $0 | $1,238 |
| Strategy63e | MES | 0.08 | 1 | $0 | $2,107 | 1 | $0 | $2,107 |
| Strategy41_Enhanced | MES | 0.09 | 1 | $0 | $1,813 | 1 | $0 | $1,813 |
| Strategy63d | MES | 0.15 | 1 | $0 | $686 | 1 | $0 | $686 |
| Strategy28 | MES | 0.00 | 1 | $0 | $34,948 | 1 | $0 | $34,948 |
| Strategy63f | MES | 0.07 | 1 | $0 | $970 | 1 | $0 | $970 |
| keyed 120b (June) | MNQ | 0.00 | 1 | $0 | $36,578 | 1 | $0 | $36,578 |
| Strategy48 | MNQ | 0.00 | 1 | $0 | $12,337 | 1 | $0 | $12,337 |

## With the same risk limit for every position

The sizes of the two rules above are set by what the cost model lets each class trade, so a few classes with several contracts at once and long holding times (Strategy25 above all) make up most of the risk. Here every class-market of NQ and ES gets the same limit instead: the largest tested size (the sizes the cost model was run at; a size in between could be a little larger) whose daily standard deviation does not exceed a cap (no position where one contract exceeds it) and which keeps at least two thirds of the one-contract Sharpe ratio (orders sent at once) or 90% of it with no more than a tenth of the exits late (orders worked over 1, 3 or 10 minutes inside the model's volume limits, as in the section below). The cap is raised until the book's capital (daily standard deviation / 0.5%) reaches 10, 25, 50 and 100 million dollars. Of class-markets of one market whose daily results have a correlation of 0.9 or more only the one with the highest Sharpe ratio is held. **Settings and the screens in the first column use the whole history or the same years: these are in-sample figures, and the section after this one says what to expect instead.**

| Class-markets | Orders | Capital aimed at | Cap: daily sd of one position | Positions (contracts NQ, ES) | Capital at 0.5% a day | Net a day | a year, % of that capital | Sharpe | Before 2024: net a day (Sharpe) | Since 2024: net a day (Sharpe) | Largest drawdown, % of the capital |
|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|
| all that pay at one contract (307) | sent at once | 10 million | $1,907 | 232 (NQ 199, ES 340) | $11.6 million | $9,482 | 20.7% | 2.60 | $3,999 (1.44) | $19,016 (4.01) | 6.1% |
| all that pay at one contract (307) | sent at once | 25 million | $3,725 | 283 (NQ 361, ES 567) | $33.2 million | $23,417 | 17.8% | 2.24 | $10,193 (1.34) | $46,413 (3.32) | 6.5% |
| all that pay at one contract (307) | sent at once | 50 million | $5,821 | 296 (NQ 524, ES 764) | $57.5 million | $36,851 | 16.2% | 2.04 | $15,853 (1.22) | $73,365 (3.00) | 6.7% |
| all that pay at one contract (307) | sent at once | 100 million | $11,369 | 299 (NQ 843, ES 1141) | $106.4 million | $63,755 | 15.1% | 1.90 | $27,463 (1.13) | $126,865 (2.82) | 7.1% |
| all that pay at one contract (244) | worked over 1 minute | 10 million | $2,384 | 209 (NQ 109, ES 209) | $14.2 million | $9,449 | 16.7% | 2.11 | $4,308 (1.35) | $18,377 (3.04) | 6.2% |
| all that pay at one contract (244) | worked over 1 minute | 25 million | $4,657 | 240 (NQ 145, ES 272) | $28.2 million | $16,258 | 14.5% | 1.83 | $7,327 (1.16) | $31,769 (2.63) | 6.3% |
| all that pay at one contract (244) | worked over 1 minute | 50 million: not reached | $22,204 | 244 (NQ 147, ES 328) | $37.2 million | $19,667 | 13.3% | 1.68 | $8,994 (1.07) | $38,200 (2.40) | 6.4% |
| all that pay at one contract (281) | worked over 3 minutes | 10 million | $1,907 | 216 (NQ 145, ES 322) | $11.1 million | $8,817 | 20.0% | 2.52 | $3,815 (1.46) | $17,505 (3.80) | 5.2% |
| all that pay at one contract (281) | worked over 3 minutes | 25 million | $3,725 | 265 (NQ 237, ES 501) | $30.9 million | $20,769 | 17.0% | 2.14 | $9,220 (1.33) | $40,825 (3.11) | 5.6% |
| all that pay at one contract (281) | worked over 3 minutes | 50 million | $7,276 | 275 (NQ 300, ES 727) | $55.7 million | $33,491 | 15.1% | 1.91 | $14,632 (1.19) | $66,240 (2.77) | 5.8% |
| all that pay at one contract (281) | worked over 3 minutes | 100 million | $43,368 | 281 (NQ 313, ES 1043) | $101.1 million | $51,350 | 12.8% | 1.61 | $23,648 (1.01) | $99,456 (2.34) | 6.5% |
| all that pay at one contract (284) | worked over 10 minutes | 10 million | $1,907 | 217 (NQ 170, ES 365) | $11.2 million | $9,372 | 21.0% | 2.65 | $3,915 (1.48) | $18,847 (4.06) | 5.6% |
| all that pay at one contract (284) | worked over 10 minutes | 25 million | $3,725 | 265 (NQ 306, ES 573) | $31.6 million | $22,948 | 18.3% | 2.31 | $10,332 (1.43) | $44,857 (3.37) | 5.8% |
| all that pay at one contract (284) | worked over 10 minutes | 50 million | $5,821 | 276 (NQ 411, ES 748) | $52.8 million | $35,503 | 17.0% | 2.14 | $16,293 (1.38) | $68,862 (3.06) | 6.2% |
| all that pay at one contract (284) | worked over 10 minutes | 100 million | $14,211 | 281 (NQ 589, ES 1129) | $107.4 million | $65,573 | 15.4% | 1.94 | $31,615 (1.32) | $124,543 (2.71) | 6.5% |
| walk-forward score above zero (157) | sent at once | 10 million | $2,980 | 130 (NQ 146, ES 194) | $13.0 million | $9,825 | 19.1% | 2.40 | $4,623 (1.60) | $18,872 (3.39) | 4.6% |
| walk-forward score above zero (157) | sent at once | 25 million | $4,657 | 149 (NQ 242, ES 289) | $27.4 million | $18,725 | 17.2% | 2.17 | $8,822 (1.46) | $35,944 (3.06) | 5.2% |
| walk-forward score above zero (157) | sent at once | 50 million | $9,095 | 152 (NQ 423, ES 469) | $54.6 million | $34,189 | 15.8% | 1.99 | $15,695 (1.31) | $66,348 (2.82) | 5.3% |
| walk-forward score above zero (157) | sent at once | 100 million | $22,204 | 157 (NQ 871, ES 864) | $117.4 million | $66,921 | 14.4% | 1.81 | $31,953 (1.22) | $127,726 (2.54) | 6.1% |
| walk-forward score above zero (126) | worked over 1 minute | 10 million | $2,980 | 110 (NQ 68, ES 103) | $10.3 million | $6,679 | 16.3% | 2.05 | $3,016 (1.35) | $13,040 (2.91) | 4.7% |
| walk-forward score above zero (126) | worked over 1 minute | 25 million: not reached | $11,369 | 126 (NQ 87, ES 147) | $21.5 million | $11,847 | 13.9% | 1.75 | $5,264 (1.08) | $23,279 (2.55) | 6.3% |
| walk-forward score above zero (144) | worked over 3 minutes | 10 million | $2,980 | 123 (NQ 104, ES 217) | $13.0 million | $9,322 | 18.0% | 2.27 | $4,148 (1.47) | $18,307 (3.24) | 4.3% |
| walk-forward score above zero (144) | worked over 3 minutes | 25 million | $5,821 | 140 (NQ 169, ES 310) | $29.7 million | $18,473 | 15.7% | 1.98 | $8,149 (1.29) | $36,402 (2.81) | 5.1% |
| walk-forward score above zero (144) | worked over 3 minutes | 50 million | $17,764 | 143 (NQ 194, ES 487) | $50.6 million | $28,245 | 14.1% | 1.77 | $12,747 (1.12) | $55,159 (2.56) | 5.6% |
| walk-forward score above zero (144) | worked over 3 minutes | 100 million: not reached | $34,694 | 144 (NQ 195, ES 534) | $60.0 million | $31,206 | 13.1% | 1.65 | $14,103 (1.00) | $60,908 (2.44) | 6.6% |
| walk-forward score above zero (146) | worked over 10 minutes | 10 million | $2,980 | 123 (NQ 116, ES 251) | $13.1 million | $9,789 | 18.9% | 2.38 | $4,466 (1.56) | $19,033 (3.38) | 4.1% |
| walk-forward score above zero (146) | worked over 10 minutes | 25 million | $4,657 | 140 (NQ 187, ES 328) | $25.8 million | $17,842 | 17.4% | 2.19 | $8,541 (1.51) | $33,995 (3.05) | 5.0% |
| walk-forward score above zero (146) | worked over 10 minutes | 50 million | $9,095 | 143 (NQ 290, ES 460) | $50.7 million | $31,810 | 15.8% | 1.99 | $15,656 (1.43) | $59,862 (2.71) | 5.6% |
| walk-forward score above zero (146) | worked over 10 minutes | 100 million | $34,694 | 146 (NQ 385, ES 756) | $103.4 million | $58,982 | 14.4% | 1.81 | $28,378 (1.26) | $112,128 (2.50) | 5.8% |
| walk-forward score of at least 0.3 (70) | sent at once | 10 million | $4,657 | 67 (NQ 121, ES 123) | $12.9 million | $9,725 | 19.1% | 2.40 | $5,605 (1.85) | $16,887 (3.15) | 6.7% |
| walk-forward score of at least 0.3 (70) | sent at once | 25 million | $9,095 | 68 (NQ 220, ES 193) | $26.8 million | $17,997 | 16.9% | 2.13 | $10,344 (1.61) | $31,304 (2.83) | 6.9% |
| walk-forward score of at least 0.3 (70) | sent at once | 50 million | $22,204 | 70 (NQ 402, ES 333) | $57.9 million | $35,383 | 15.4% | 1.94 | $21,082 (1.52) | $60,251 (2.52) | 7.7% |
| walk-forward score of at least 0.3 (70) | sent at once | 100 million | $67,763 | 70 (NQ 687, ES 507) | $105.1 million | $61,726 | 14.8% | 1.86 | $37,615 (1.47) | $103,653 (2.41) | 7.8% |
| walk-forward score of at least 0.3 (53) | worked over 1 minute | 10 million: not reached | $4,657 | 52 (NQ 43, ES 39) | $7.9 million | $5,009 | 15.9% | 2.01 | $2,898 (1.62) | $8,673 (2.57) | 7.8% |
| walk-forward score of at least 0.3 (63) | worked over 3 minutes | 10 million | $4,657 | 61 (NQ 79, ES 126) | $10.9 million | $7,671 | 17.8% | 2.24 | $4,042 (1.65) | $13,973 (3.02) | 7.4% |
| walk-forward score of at least 0.3 (63) | worked over 3 minutes | 25 million | $34,694 | 63 (NQ 103, ES 185) | $25.5 million | $15,182 | 15.0% | 1.89 | $8,153 (1.30) | $27,389 (2.63) | 6.3% |
| walk-forward score of at least 0.3 (63) | worked over 3 minutes | 50 million: not reached | $34,694 | 63 (NQ 103, ES 185) | $25.5 million | $15,182 | 15.0% | 1.89 | $8,153 (1.30) | $27,389 (2.63) | 6.3% |
| walk-forward score of at least 0.3 (65) | worked over 10 minutes | 10 million | $4,657 | 62 (NQ 97, ES 162) | $11.7 million | $9,001 | 19.3% | 2.43 | $5,133 (1.90) | $15,719 (3.17) | 7.3% |
| walk-forward score of at least 0.3 (65) | worked over 10 minutes | 25 million | $11,369 | 64 (NQ 169, ES 273) | $27.5 million | $18,817 | 17.2% | 2.17 | $11,380 (1.77) | $31,732 (2.75) | 7.9% |
| walk-forward score of at least 0.3 (65) | worked over 10 minutes | 50 million | $43,368 | 65 (NQ 205, ES 354) | $50.2 million | $31,397 | 15.8% | 1.98 | $18,391 (1.52) | $53,982 (2.61) | 6.4% |
| walk-forward score of at least 0.3 (65) | worked over 10 minutes | 100 million: not reached | $67,763 | 65 (NQ 206, ES 380) | $57.0 million | $33,792 | 14.9% | 1.88 | $19,709 (1.40) | $58,247 (2.51) | 6.6% |
| strongest evidence (24) | sent at once | 10 million | $9,095 | 22 (NQ 68, ES 38) | $12.5 million | $7,313 | 14.7% | 1.85 | $3,816 (1.38) | $13,395 (2.48) | 6.8% |
| strongest evidence (24) | sent at once | 25 million | $22,204 | 24 (NQ 140, ES 63) | $31.3 million | $16,563 | 13.3% | 1.68 | $8,828 (1.27) | $30,012 (2.22) | 7.4% |
| strongest evidence (24) | sent at once | 50 million | $43,368 | 24 (NQ 217, ES 105) | $52.4 million | $26,769 | 12.9% | 1.62 | $14,425 (1.23) | $48,233 (2.15) | 7.7% |
| strongest evidence (24) | sent at once | 100 million | $132,349 | 24 (NQ 363, ES 232) | $105.5 million | $48,152 | 11.5% | 1.45 | $25,590 (1.04) | $87,384 (1.97) | 7.5% |
| strongest evidence (17) | worked over 1 minute | 10 million: not reached | $3,725 | 15 (NQ 14, ES 8) | $3.2 million | $1,801 | 14.0% | 1.76 | $1,001 (1.48) | $3,191 (2.23) | 9.0% |
| strongest evidence (23) | worked over 3 minutes | 10 million | $22,204 | 23 (NQ 39, ES 44) | $13.1 million | $6,757 | 13.0% | 1.63 | $3,781 (1.23) | $11,926 (2.16) | 7.5% |
| strongest evidence (23) | worked over 3 minutes | 25 million: not reached | $34,694 | 23 (NQ 39, ES 45) | $14.8 million | $7,259 | 12.4% | 1.56 | $4,036 (1.14) | $12,854 (2.10) | 6.9% |
| strongest evidence (24) | worked over 10 minutes | 10 million | $9,095 | 22 (NQ 57, ES 52) | $11.4 million | $6,862 | 15.2% | 1.92 | $4,002 (1.58) | $11,830 (2.43) | 8.0% |
| strongest evidence (24) | worked over 10 minutes | 25 million | $34,694 | 24 (NQ 83, ES 99) | $26.5 million | $15,016 | 14.3% | 1.80 | $8,462 (1.37) | $26,396 (2.37) | 7.2% |
| strongest evidence (24) | worked over 10 minutes | 50 million: not reached | $67,763 | 24 (NQ 85, ES 100) | $33.0 million | $17,025 | 13.0% | 1.64 | $10,019 (1.28) | $29,190 (2.12) | 7.1% |

"Walk-forward score" is that of the class's first search on that market (README); "strongest evidence" is the README's list. A position of one contract is an integer step: at small caps many classes are left out because one contract is already above the cap; the micros (one tenth) fill that gap, at the micros' own costs.

## What settings chosen from earlier years earned in later ones

Everything above and below uses settings chosen on the same history. This section does not (what hindsight is left in it is said below; the class-markets themselves are those in the book today, which was decided with the whole history in view): for every class the search of its first grid was repeated a year at a time, settings chosen from the earlier years of NQ and ES and read in the
following year (2021 to 2026-11-13; optimizer runs with Standard fills and approximate costs). Each class-market's daily result is divided by the market's average daily range, so that every one counts the same in every year, and the series
are added up with equal weights, one contract of each, no sizes. The author's set-ups, the set each first search ranked first with the whole history in view, and the delivered versions are read on the same days (381 of the 399 series have test dates, 378 of the 391 of the delivered versions; most start in 2021, two in 2022, four in 2024); the last two are in sample.
The delivered versions are their final runs (one-minute fills where NinjaTrader allows them, full modeled costs); for many class-markets they are another set than the first search's. The classes came into this folder in the order of an earlier
back-test's Sharpe ratio after publication, which flatters the author's set-ups (and, less, the walk-forward) of the first classes delivered.

| Classes | Market | Class-markets | Walk-forward: Sharpe ratio of the book (mean of the single ones) | The author's set-ups, where they are a set of the grid | First search's set of the whole history (in sample, optimizer's runs) | Delivered versions (in sample, final runs) | Walk-forward book by year |
|---|---|---:|---:|---:|---:|---:|---|
| author's classes | NQ | 181 | **−0.50** (0.06) | −1.35 (−0.06; 176 class-markets) | 0.63 (0.44) | 1.09 (0.44; 179 class-markets) | 2021 −0.41, 2022 −1.97, 2023 0.63, 2024 −0.18, 2025 −0.32, 2026 −0.69 |
| author's classes | ES | 179 | **−1.46** (−0.26) | −2.05 (−0.52; 174 class-markets) | −0.12 (0.13) | 0.52 (0.32; 173 class-markets) | 2021 −1.62, 2022 −2.48, 2023 −0.67, 2024 −1.14, 2025 −1.42, 2026 −1.49 |
| author's classes | NQ and ES | 360 | **−1.06** (−0.10) | −1.83 (−0.29; 350 class-markets) | 0.25 (0.28) | 0.82 (0.38; 352 class-markets) | 2021 −1.12, 2022 −2.30, 2023 −0.08, 2024 −0.73, 2025 −0.94, 2026 −1.17 |
| all versions in the book | NQ | 202 | **−0.44** (0.04) | −1.40 (−0.12; 196 class-markets) | 0.69 (0.42) | 1.15 (0.43; 198 class-markets) | 2021 −0.50, 2022 −1.82, 2023 0.71, 2024 −0.11, 2025 −0.26, 2026 −0.63 |
| all versions in the book | ES | 200 | **−1.49** (−0.31) | −2.21 (−0.64; 194 class-markets) | −0.10 (0.08) | 0.54 (0.29; 192 class-markets) | 2021 −1.74, 2022 −2.46, 2023 −0.75, 2024 −1.19, 2025 −1.33, 2026 −1.54 |
| all versions in the book | NQ and ES | 402 | **−1.04** (−0.13) | −1.94 (−0.38; 390 class-markets) | 0.29 (0.25) | 0.86 (0.36; 390 class-markets) | 2021 −1.22, 2022 −2.21, 2023 −0.08, 2024 −0.73, 2025 −0.86, 2026 −1.16 |

**Side by side.** The author's settings and the optimized ones of a class take partly different trades (mean correlation of their daily results in the walk-forward: NQ 0.31, ES 0.31). With every series scaled to the same risk, half of it in each, the walk-forward book of the author's classes has a Sharpe ratio of 0.02 on NQ (0.43 the walk-forward sets alone, −0.46 the author's set-ups alone); −2.85 on ES (−1.58 the walk-forward sets alone, −4.05 the author's set-ups alone). Half of each is better than the author's set-ups and worse than the walk-forward sets alone, on both markets: running both versions side by side lowers the risk-adjusted return (whether their orders come at other minutes was not measured). (The scaling uses each series' standard deviation of the whole period, so it is a comparison, not a rule one could have followed.)

The step from the first search's in-sample column to the walk-forward is the price of choosing with the whole history in view; the delivered column differs in costs, fills and population too (for the 155 class-markets whose delivered settings are the first search's set the combined Sharpe ratio is 0.28 in the optimizer's runs and 0.22 in the final runs). On ES the walk-forward book loses, so the ES (and MES) figures of this folder rest on the in-sample choice far more than the NQ figures do.

## More contracts without larger orders

A class can run on neighbouring bar periods side by side, each chart with a part of the contracts. Test inside the first grids of 12 classes of this folder, walk-forward (settings chosen from the earlier years of NQ and ES, read in the following year; optimizer runs, approximate costs; range-normalized Sharpe ratio, mean over classes and over NQ and ES): the chosen set alone 0.30, the chosen set on its own and on the two neighbouring bar periods of the grid, a third of the contracts each (a half at the edge of a grid), 0.31; the chosen set and all its neighbours 0.26; five different neighbourhoods 0.27; all bar periods of the grid 0.21. Spreading over the two neighbouring bar periods costs no risk-adjusted return in this test (a set at the edge of its grid has one neighbour only, so two charts); spreading further does cost some. The test reads daily results: that the orders then come at other minutes was not measured, and it takes a contract for every chart.

## With every order inside the model's volume limits

The tables above send each order at once. Here every order of the delivered versions is *worked*: released a minute at a time, never more than the model's limits allow (0.75% of a minute's volume on NQ and 1% on ES for an
order sent at once, 3% and 5% for one worked through the minute). What has not filled of an entry after the schedule's minutes is canceled; an exit continues until the position is flat and counts as late when it
is not finished in time. The sizes are the steps of a fixed ladder, taken from the smallest on up to the one with the most net result a day, and the ladder ends at the first step with more than a tenth of the exits late or that the model cannot price; of these each position takes the last step before the first one that keeps less than 90% (two thirds) of its
one-contract Sharpe ratio in the same replay, or the one with the most net result a day (so a position that loses at one contract and pays at a larger size can be held). A fill that waits is priced at the average of its minute's open, high, low and close; an order small enough to go at once, a resting target and a stop in its own minute keep the recorded price; what a target leaves unfilled goes at the minute's open. The classes have no setting that does this: the replay shows what an execution program that slices
orders could carry, in the model, on the same history the settings were chosen on. Every entry is worked as a market order, also that of a class that enters with resting limit orders; the volume limits count the orders of one class on one side,
not those of other classes; a strategy's own deadline (Strategy253's announcement) is not known to the replay; days run to 2026-11-16, when the last orders settle. This worked-order book uses NQ and ES only. The study also made ledgers for MNQ and MES ([decision log](DECISIONS.md)).

| Orders worked over | Each position at the size that | Positions given a size above zero | Net a day | Sharpe | Since 2024: net a day, Sharpe | Largest drawdown | Capital at 0.5% a day | Share of $50 million |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 minute | keeps 90% of the one-contract Sharpe ratio | 259 of 396 | $19,888 | 1.66 | $38,531, 2.39 | $2,490,069 | $38.01 million | 76% |
| 1 minute | keeps two thirds of it | 259 of 396 | $24,379 | 1.46 | $49,484, 2.25 | $3,742,831 | $52.98 million | 106% |
| 1 minute | has the most net profit a day | 260 of 396 | $25,711 | 1.29 | $55,873, 2.13 | $4,668,736 | $63.42 million | 127% |
| 3 minutes | keeps 90% of the one-contract Sharpe ratio | 289 of 396 | $51,879 | 1.59 | $100,222, 2.32 | $6,713,569 | $103.30 million | 207% |
| 3 minutes | keeps two thirds of it | 289 of 396 | $69,958 | 1.42 | $140,496, 2.19 | $10,946,161 | $156.41 million | 313% |
| 3 minutes | has the most net profit a day | 292 of 396 | $73,575 | 1.22 | $162,384, 2.06 | $14,803,108 | $191.05 million | 382% |
| 10 minutes | keeps 90% of the one-contract Sharpe ratio | 292 of 396 | $107,469 | 1.66 | $194,908, 2.27 | $13,438,244 | $206.08 million | 412% |
| 10 minutes | keeps two thirds of it | 292 of 396 | $147,165 | 1.43 | $281,782, 2.09 | $23,385,929 | $326.20 million | 652% |
| 10 minutes | has the most net profit a day | 297 of 396 | $154,383 | 1.26 | $317,892, 1.96 | $30,377,841 | $389.18 million | 778% |

Per position, orders worked over 10 minutes (net result a day, the Sharpe ratio in brackets):

| Strategy | Market | Version | One contract | Last size with exits on time | Keeps 90% of the Sharpe | Keeps two thirds | Most net a day |
|---|---|---|---|---|---:|---:|---:|
| AutoStrategy83 | ES | `s2` | $171 (0.68; 0.0% late) | 30 (40: 16.6% late) | 30: $4,808 (0.66) | 30: $4,808 (0.66) | 30: $4,808 (0.66) |
| AutoStrategy33 | ES | `s2` | $89 (0.84; 0.1% late) | 50 (75: 15.7% late) | 50: $4,016 (0.94) | 50: $4,016 (0.94) | 50: $4,016 (0.94) |
| Strategy3_B_Enhanced | ES | `s2` | $121 (1.09; 0.0% late) | 50 (75: 24.6% late) | 8: $891 (1.02) | 40: $3,327 (0.76) | 50: $3,882 (0.71) |
| Strategy40rev | ES | `s2` | $141 (1.09; 0.0% late) | 25 (30: 11.6% late) | 25: $3,592 (1.16) | 25: $3,592 (1.16) | 25: $3,592 (1.16) |
| AIStrategy9LongandShort | ES | `s2` | $98 (0.85; 0.2% late) | 50 (75: 20.8% late) | 8: $715 (0.78) | 50: $3,080 (0.59) | 50: $3,080 (0.59) |
| Strategy61b | ES | `s2` | $70 (1.10; 0.0% late) | 50 (75: 15.3% late) | 30: $1,892 (1.00) | 50: $2,901 (0.96) | 50: $2,901 (0.96) |
| AutoStrategy81 | ES | `s2` | $194 (0.66; 0.0% late) | 15 (20: 11.2% late) | 12: $2,136 (0.61) | 15: $2,605 (0.59) | 15: $2,605 (0.59) |
| Strategy46 | ES | `s1` | $37 (0.56; 0.0% late) | 100 (end of the ladder) | 100: $2,504 (0.76) | 100: $2,504 (0.76) | 100: $2,504 (0.76) |
| AutoStrategy77 | ES | `s1` | $81 (1.29; 0.2% late) | 50 (75: 15.8% late) | 30: $2,056 (1.17) | 50: $2,482 (1.00) | 50: $2,482 (1.00) |
| AutoStrategy | ES | `s1b` | $67 (0.76; 0.0% late) | 50 (75: 21.6% late) | 25: $1,509 (0.70) | 50: $2,400 (0.59) | 50: $2,400 (0.59) |
| Strategy25 | NQ | `s2` | $798 (0.62; 2.1% late) | 3 (4: 12.5% late) | 3: $2,312 (0.61) | 3: $2,312 (0.61) | 3: $2,312 (0.61) |
| Strategy3_D_Enhanced | NQ | `s1h` | $204 (0.86; 0.0% late) | 100 (end of the ladder) | 4: $746 (0.79) | 12: $1,656 (0.59) | 20: $2,163 (0.47) |
| Strategy42 | ES | `s1b` | $55 (0.84; 0.0% late) | 50 (75: 28.1% late) | 30: $1,407 (0.77) | 50: $2,031 (0.71) | 50: $2,031 (0.71) |
| AutoStrategy55 | ES | `s2` | $49 (0.71; 0.0% late) | 100 (end of the ladder) | 25: $1,036 (0.65) | 75: $2,025 (0.62) | 75: $2,025 (0.62) |
| AutoStrategy94 | ES | `s2` | $236 (0.41; 0.1% late) | 10 (12: 11.1% late) | 8: $1,682 (0.37) | 10: $2,007 (0.35) | 10: $2,007 (0.35) |
| Strategy25 | ES | `s2` | $498 (0.70; 0.2% late) | 4 (5 not priced) | 4: $1,974 (0.69) | 4: $1,974 (0.69) | 4: $1,974 (0.69) |
| Strategy40 | ES | `s2` | $47 (0.72; 0.0% late) | 50 (75: 10.2% late) | 40: $1,570 (0.65) | 50: $1,921 (0.64) | 50: $1,921 (0.64) |
| keyed 120a (June) | ES | `s1b` | $67 (0.64; 0.0% late) | 40 (50: 10.9% late) | 25: $1,475 (0.59) | 40: $1,884 (0.48) | 40: $1,884 (0.48) |
| Strategy46e | ES | `s2` | $31 (0.50; 0.0% late) | 100 (end of the ladder) | 100: $1,855 (0.63) | 100: $1,855 (0.63) | 100: $1,855 (0.63) |
| Strategy15c_Enhanced | ES | `s2` | $39 (0.79; 0.0% late) | 50 (75: 25.1% late) | 50: $1,789 (0.71) | 50: $1,789 (0.71) | 50: $1,789 (0.71) |
| Strategy66a | ES | `s2` | $51 (0.86; 0.0% late) | 50 (75: 17.8% late) | 12: $547 (0.78) | 50: $1,648 (0.66) | 50: $1,648 (0.66) |
| Strategy45 | ES | `s2` | $36 (1.10; 0.0% late) | 50 (75: 25.8% late) | 50: $1,610 (1.07) | 50: $1,610 (1.07) | 50: $1,610 (1.07) |
| AutoStrategy83 | NQ | `s2` | $332 (0.93; 0.7% late) | 5 (6: 10.6% late) | 5: $1,606 (0.91) | 5: $1,606 (0.91) | 5: $1,606 (0.91) |
| keyed 115 | NQ | `s1c` | $149 (1.03; 0.3% late) | 75 (100: 19.8% late) | 2: $281 (0.98) | 8: $832 (0.74) | 30: $1,587 (0.38) |
| Strategy23 | ES | `s2` | $49 (0.94; 0.0% late) | 50 (75: 13.7% late) | 6: $268 (0.87) | 50: $1,567 (0.65) | 50: $1,567 (0.65) |
| Strategy6 | ES | `s2` | $75 (0.54; 0.0% late) | 50 (75: 17.3% late) | 10: $706 (0.52) | 30: $1,545 (0.40) | 30: $1,545 (0.40) |
| Strategy6 | NQ | `s2` | $305 (1.23; 0.8% late) | 6 (8: 13.0% late) | 3: $830 (1.13) | 6: $1,534 (1.08) | 6: $1,534 (1.08) |
| Strategy26 | ES | `s1b` | $46 (0.62; 0.0% late) | 50 (75: 19.8% late) | 8: $340 (0.58) | 50: $1,524 (0.49) | 50: $1,524 (0.49) |
| Strategy3_B_Enhanced | NQ | `s2` | $262 (1.33; 0.7% late) | 6 (8: 14.6% late) | 6: $1,498 (1.28) | 6: $1,498 (1.28) | 6: $1,498 (1.28) |
| Strategy9_Enhanced | ES | `s1b` | $48 (0.64; 0.0% late) | 50 (75: 30.8% late) | 6: $263 (0.58) | 30: $1,024 (0.46) | 50: $1,497 (0.40) |
| AutoStrategy92 | ES | `s2` | $183 (0.33; 0.0% late) | 12 (15: 11.4% late) | 3: $505 (0.30) | 12: $1,476 (0.22) | 12: $1,476 (0.22) |
| AutoStrategy76 | ES | `s1` | $54 (0.55; 0.1% late) | 30 (40: 10.8% late) | 30: $1,432 (0.53) | 30: $1,432 (0.53) | 30: $1,432 (0.53) |
| Strategy13 | ES | `s2` | $46 (0.35; 0.1% late) | 50 (75: 18.3% late) | 6: $257 (0.33) | 50: $1,414 (0.24) | 50: $1,414 (0.24) |
| AIStrategy9LongandShort | NQ | `s2` | $191 (0.92; 1.0% late) | 8 (10: 16.4% late) | 8: $1,372 (0.85) | 8: $1,372 (0.85) | 8: $1,372 (0.85) |
| Strategy40rev | NQ | `s2` | $233 (0.97; 1.6% late) | 6 (8: 12.7% late) | 6: $1,362 (0.99) | 6: $1,362 (0.99) | 6: $1,362 (0.99) |
| Strategy39_Enhanced | ES | `s1` | $52 (0.69; 0.0% late) | 25 (30: 12.7% late) | 25: $1,356 (0.70) | 25: $1,356 (0.70) | 25: $1,356 (0.70) |
| Strategy43 | ES | `s2` | $30 (0.33; 0.2% late) | 50 (75: 24.4% late) | 50: $1,314 (0.33) | 50: $1,314 (0.33) | 50: $1,314 (0.33) |
| Strategy11 | ES | `s1` | $36 (0.32; 0.0% late) | 50 (75: 20.4% late) | 1: $36 (0.32) | 50: $1,214 (0.24) | 50: $1,214 (0.24) |
| Strategy9 | ES | `s1` | $42 (0.42; 0.0% late) | 50 (75: 19.7% late) | 2: $78 (0.39) | 50: $1,185 (0.29) | 50: $1,185 (0.29) |
| Strategy29 | ES | `s2` | $29 (0.29; 0.0% late) | 50 (75: 24.6% late) | 20: $563 (0.29) | 50: $1,182 (0.25) | 50: $1,182 (0.25) |
| Strategy28 | ES | `s2` | $33 (0.35; 0.1% late) | 50 (75: 22.0% late) | 10: $298 (0.32) | 50: $1,172 (0.28) | 50: $1,172 (0.28) |
| AutoStrategy90 | ES | `s1b` | $144 (0.32; 0.0% late) | 12 (15: 10.9% late) | 3: $401 (0.30) | 10: $1,028 (0.23) | 12: $1,130 (0.21) |
| Strategy51 | ES | `s1b` | $30 (0.78; 0.0% late) | 50 (75: 18.6% late) | 12: $320 (0.71) | 50: $1,094 (0.68) | 50: $1,094 (0.68) |
| Strategy43 | NQ | `s2` | $186 (1.12; 0.2% late) | 6 (8: 16.8% late) | 6: $1,089 (1.13) | 6: $1,089 (1.13) | 6: $1,089 (1.13) |
| Strategy14 | NQ | `s2` | $198 (0.93; 0.6% late) | 6 (8: 12.8% late) | 6: $1,076 (0.87) | 6: $1,076 (0.87) | 6: $1,076 (0.87) |
| Strategy60 | NQ | `s2` | $198 (1.07; 2.2% late) | 6 (8: 12.9% late) | 6: $1,056 (0.97) | 6: $1,056 (0.97) | 6: $1,056 (0.97) |
| Strategy31 | NQ | `s1b` | $171 (0.91; 1.9% late) | 6 (8: 13.0% late) | 6: $1,035 (0.96) | 6: $1,035 (0.96) | 6: $1,035 (0.96) |
| Strategy66b | NQ | `s2` | $174 (0.72; 0.5% late) | 6 (8: 14.0% late) | 6: $1,030 (0.72) | 6: $1,030 (0.72) | 6: $1,030 (0.72) |
| Strategy60 | ES | `s2` | $73 (0.70; 0.1% late) | 30 (40: 10.2% late) | 6: $396 (0.64) | 15: $786 (0.51) | 30: $1,023 (0.34) |
| Strategy3 | NQ | `s1b` | $194 (0.72; 1.9% late) | 6 (8 not priced) | 3: $524 (0.66) | 6: $1,000 (0.65) | 6: $1,000 (0.65) |
| AutoStrategy77 | NQ | `s1` | $136 (1.16; 1.1% late) | 8 (10: 17.3% late) | 8: $968 (1.11) | 8: $968 (1.11) | 8: $968 (1.11) |
| Strategy42_A_Enhanced | ES | `s2` | $22 (0.80; 0.0% late) | 50 (75: 34.9% late) | 30: $601 (0.74) | 50: $947 (0.70) | 50: $947 (0.70) |
| Strategy77c_B_Enhanced | ES | `s2` | $49 (0.51; 0.1% late) | 50 (75: 22.9% late) | 5: $223 (0.47) | 20: $659 (0.35) | 50: $946 (0.20) |
| Strategy9_Enhanced | NQ | `s1b` | $162 (1.25; 0.5% late) | 6 (8: 17.3% late) | 6: $946 (1.22) | 6: $946 (1.22) | 6: $946 (1.22) |
| Strategy39 | ES | `s2` | $45 (0.56; 0.0% late) | 25 (30: 14.2% late) | 6: $244 (0.51) | 25: $892 (0.47) | 25: $892 (0.47) |
| keyed 159 | NQ | `s2c` | $56 (0.74; 0.0% late) | 75 (100: 16.9% late) | 10: $460 (0.67) | 20: $718 (0.52) | 40: $887 (0.32) |
| Strategy732023to2024v3 | ES | `s1` | $300 (0.31; 1.5% late) | 3 (4: 15.9% late) | 3: $883 (0.32) | 3: $883 (0.32) | 3: $883 (0.32) |
| Strategy11 | NQ | `s1` | $160 (0.74; 0.5% late) | 6 (8: 14.1% late) | 6: $848 (0.67) | 6: $848 (0.67) | 6: $848 (0.67) |
| Strategy13 | NQ | `s2` | $156 (0.68; 0.5% late) | 6 (8: 12.8% late) | 6: $841 (0.63) | 6: $841 (0.63) | 6: $841 (0.63) |
| Strategy3_C_Enhanced | NQ | `s2` | $130 (0.70; 0.2% late) | 75 (100: 12.6% late) | 2: $251 (0.68) | 6: $530 (0.48) | 20: $836 (0.23) |
| AutoStrategy78 | ES | `s2` | $74 (0.71; 0.1% late) | 40 (50: 11.9% late) | 5: $337 (0.64) | 15: $759 (0.50) | 20: $829 (0.41) |
| Strategy50c1 | ES | `s2` | $21 (0.56; 0.5% late) | 40 (50: 12.3% late) | 40: $811 (0.53) | 40: $811 (0.53) | 40: $811 (0.53) |
| Strategy40 | NQ | `s2` | $90 (0.94; 0.9% late) | 10 (12: 10.0% late) | 10: $810 (0.87) | 10: $810 (0.87) | 10: $810 (0.87) |
| Strategy66b | ES | `s2` | $43 (0.32; 0.0% late) | 50 (75: 20.5% late) | 5: $196 (0.30) | 15: $462 (0.23) | 50: $787 (0.13) |
| Strategy95 | NQ | `s1` | $100 (0.94; 1.8% late) | 8 (10: 16.0% late) | 8: $758 (0.92) | 8: $758 (0.92) | 8: $758 (0.92) |
| Strategy62 | ES | `s2` | $18 (0.43; 0.0% late) | 50 (75: 21.2% late) | 20: $314 (0.40) | 50: $750 (0.41) | 50: $750 (0.41) |
| Strategy30 | ES | `s2` | $27 (0.44; 0.3% late) | 50 (75: 24.3% late) | 20: $488 (0.41) | 40: $707 (0.33) | 50: $749 (0.29) |
| Strategy46c | ES | `s2` | $15 (1.07; 0.0% late) | 100 (end of the ladder) | 100: $718 (1.09) | 100: $718 (1.09) | 100: $718 (1.09) |
| Strategy1 | NQ | `s1` | $133 (0.75; 0.6% late) | 6 (8: 14.0% late) | 6: $712 (0.70) | 6: $712 (0.70) | 6: $712 (0.70) |
| keyed 134 | NQ | `s1c` | $40 (0.58; 0.2% late) | 100 (end of the ladder) | 8: $284 (0.54) | 20: $539 (0.41) | 40: $703 (0.27) |
| AutoStrategy88 | ES | `s1` | $59 (0.49; 0.0% late) | 25 (30: 11.8% late) | 3: $158 (0.44) | 10: $390 (0.33) | 25: $703 (0.24) |
| Strategy77c_B_Enhanced | NQ | `s2` | $120 (0.70; 0.6% late) | 6 (8: 15.5% late) | 6: $690 (0.68) | 6: $690 (0.68) | 6: $690 (0.68) |
| Strategy61b | NQ | `s2` | $97 (0.82; 0.8% late) | 8 (10: 13.6% late) | 6: $520 (0.74) | 8: $675 (0.72) | 8: $675 (0.72) |
| Strategy7202122 | ES | `s2` | $62 (0.53; 0.0% late) | 50 (75: 20.5% late) | 3: $169 (0.49) | 12: $488 (0.36) | 25: $659 (0.24) |
| Strategy32 | NQ | author's settings | $84 (0.87; 0.6% late) | 8 (10: 13.7% late) | 8: $639 (0.86) | 8: $639 (0.86) | 8: $639 (0.86) |
| Strategy8 | ES | `s2` | $79 (0.51; 0.0% late) | 50 (75: 11.4% late) | 2: $147 (0.47) | 8: $424 (0.34) | 20: $631 (0.21) |
| AutoStrategy55 | NQ | `s2` | $103 (0.74; 0.3% late) | 8 (10: 12.5% late) | 6: $519 (0.67) | 8: $629 (0.63) | 8: $629 (0.63) |
| Strategy3_D_Enhanced | ES | `s1h` | $64 (0.51; 0.0% late) | 100 (end of the ladder) | 4: $237 (0.47) | 12: $511 (0.34) | 20: $626 (0.25) |
| keyed 120a Enhanced (July) | ES | `s1` | $24 (0.26; 0.0% late) | 50 (75 not priced) | 15: $343 (0.24) | 30: $534 (0.19) | 50: $625 (0.13) |
| Manus | ES | `s2` | $22 (0.69; 0.0% late) | 50 (75: 35.4% late) | 5: $102 (0.63) | 25: $373 (0.46) | 50: $617 (0.38) |
| Strategy29 | NQ | `s2` | $119 (0.61; 1.1% late) | 6 (8: 16.3% late) | 4: $437 (0.57) | 6: $617 (0.54) | 6: $617 (0.54) |
| Strategy8 | NQ | `s2` | $176 (0.62; 0.4% late) | 8 (10: 12.4% late) | 2: $327 (0.58) | 4: $517 (0.47) | 6: $582 (0.36) |
| Strategy39 | NQ | `s2` | $68 (0.56; 1.1% late) | 8 (10: 16.2% late) | 8: $575 (0.58) | 8: $575 (0.58) | 8: $575 (0.58) |
| Strategy50a1 | ES | `s1` | $23 (0.45; 0.0% late) | 50 (75: 20.1% late) | 6: $125 (0.41) | 30: $465 (0.32) | 50: $572 (0.24) |
| keyed 120a (June) | NQ | `s1b` | $126 (0.66; 0.9% late) | 5 (6: 10.7% late) | 5: $570 (0.62) | 5: $570 (0.62) | 5: $570 (0.62) |
| AutoStrategy81 | NQ | `s2` | $281 (0.57; 1.0% late) | 2 (3: 10.4% late) | 2: $553 (0.56) | 2: $553 (0.56) | 2: $553 (0.56) |
| Strategy47 | ES | `s2` | $18 (0.93; 0.3% late) | 40 (50: 12.5% late) | 20: $312 (0.85) | 40: $548 (0.75) | 40: $548 (0.75) |
| keyed 115 | ES | `s1c` | $59 (0.81; 0.0% late) | 100 (end of the ladder) | 2: $109 (0.74) | 6: $246 (0.56) | 25: $533 (0.29) |
| Strategy61a | ES | author's settings | $12 (0.84; 0.0% late) | 50 (75: 12.8% late) | 50: $531 (0.80) | 50: $531 (0.80) | 50: $531 (0.80) |
| Strategy1_Enhanced | ES | `s1` | $25 (0.33; 0.1% late) | 50 (75: 26.1% late) | 8: $177 (0.30) | 20: $348 (0.24) | 50: $521 (0.14) |
| Strategy66a | NQ | `s2` | $86 (0.88; 0.5% late) | 6 (8: 13.4% late) | 6: $508 (0.90) | 6: $508 (0.90) | 6: $508 (0.90) |
| Strategy28 | NQ | `s2` | $85 (0.50; 0.8% late) | 6 (8: 13.1% late) | 6: $493 (0.49) | 6: $493 (0.49) | 6: $493 (0.49) |
| Strategy39_Enhanced | NQ | `s1` | $52 (0.45; 0.0% late) | 8 (10: 13.0% late) | 8: $489 (0.56) | 8: $489 (0.56) | 8: $489 (0.56) |
| AutoStrategy92 | NQ | `s2` | $485 (0.62; 2.9% late) | 1 (2: 12.1% late) | 1: $485 (0.62) | 1: $485 (0.62) | 1: $485 (0.62) |
| Strategy83b | ES | `s1b` | $14 (0.42; 0.6% late) | 50 (75: 32.7% late) | 3: $37 (0.38) | 50: $478 (0.30) | 50: $478 (0.30) |
| Strategy1_Enhanced | NQ | `s1` | $83 (0.66; 0.6% late) | 6 (8: 13.3% late) | 6: $465 (0.63) | 6: $465 (0.63) | 6: $465 (0.63) |
| keyed 210B | NQ | `s2` | $99 (0.61; 0.6% late) | 6 (8: 12.8% late) | 3: $273 (0.56) | 6: $461 (0.47) | 6: $461 (0.47) |
| Strategy50c1 | NQ | `s2` | $44 (0.69; 1.4% late) | 10 (12: 12.0% late) | 10: $455 (0.71) | 10: $455 (0.71) | 10: $455 (0.71) |
| CHAuthorityVWAP_Simple_Fixed | NQ | `s2a` | $60 (1.00; 0.6% late) | 8 (10: 14.8% late) | 8: $449 (0.96) | 8: $449 (0.96) | 8: $449 (0.96) |
| AutoStrategy33 | NQ | `s2` | $75 (0.38; 0.1% late) | 6 (8: 15.0% late) | 6: $449 (0.40) | 6: $449 (0.40) | 6: $449 (0.40) |
| Strategy59 | NQ | `s2` | $79 (0.88; 0.0% late) | 6 (8: 16.7% late) | 6: $444 (0.86) | 6: $444 (0.86) | 6: $444 (0.86) |
| keyed 210A | NQ | `s2` | $93 (0.74; 0.6% late) | 6 (8: 13.7% late) | 3: $259 (0.70) | 6: $441 (0.60) | 6: $441 (0.60) |
| Strategy2 | NQ | `s1b` | $101 (0.89; 0.9% late) | 5 (6: 10.1% late) | 4: $352 (0.80) | 5: $436 (0.80) | 5: $436 (0.80) |
| Strategy50d | ES | `s2` | $15 (0.61; 0.0% late) | 30 (40: 10.6% late) | 30: $432 (0.59) | 30: $432 (0.59) | 30: $432 (0.59) |
| AutoStrategy90 | NQ | `s1b` | $237 (0.45; 2.0% late) | 2 (3: 23.5% late) | 1: $237 (0.45) | 2: $425 (0.41) | 2: $425 (0.41) |
| AutoStrategy | NQ | `s1b` | $101 (0.67; 0.6% late) | 5 (6: 11.0% late) | 2: $191 (0.63) | 5: $420 (0.56) | 5: $420 (0.56) |
| Strategy12 | NQ | `s2` | $105 (0.40; 1.5% late) | 6 (8: 12.3% late) | 3: $305 (0.39) | 6: $419 (0.28) | 6: $419 (0.28) |
| AIStrategy6ShortandLong | NQ | `s1b` | $85 (0.60; 0.4% late) | 8 (10: 10.0% late) | 4: $298 (0.56) | 8: $417 (0.41) | 8: $417 (0.41) |
| Strategy3_A_Enhanced | NQ | `s1h` | $67 (0.55; 0.3% late) | 50 (75: 10.8% late) | 4: $242 (0.50) | 8: $356 (0.37) | 15: $406 (0.23) |
| Strategy26 | NQ | `s1b` | $90 (0.70; 0.9% late) | 6 (8: 14.2% late) | 3: $243 (0.64) | 6: $404 (0.54) | 6: $404 (0.54) |
| Strategy6_B_Enhanced | NQ | `s2h` | $105 (0.71; 1.1% late) | 4 (5: 11.2% late) | 4: $403 (0.69) | 4: $403 (0.69) | 4: $403 (0.69) |
| Strategy46 | NQ | `s1` | $77 (0.82; 0.6% late) | 6 (8: 10.6% late) | 6: $402 (0.84) | 6: $402 (0.84) | 6: $402 (0.84) |
| keyed 120a Enhanced (July) | NQ | `s1` | $66 (0.39; 0.6% late) | 6 (8: 15.7% late) | 6: $394 (0.39) | 6: $394 (0.39) | 6: $394 (0.39) |
| AutoStrategy93 | NQ | `s1` | $132 (1.17; 1.0% late) | 3 (4: 13.1% late) | 3: $379 (1.13) | 3: $379 (1.13) | 3: $379 (1.13) |
| Strategy49_A_Enhanced | ES | `s2` | $12 (0.53; 0.0% late) | 50 (75: 21.7% late) | 6: $65 (0.48) | 40: $316 (0.36) | 50: $378 (0.34) |
| Strategy30 | NQ | `s2` | $80 (0.69; 1.7% late) | 5 (6: 12.1% late) | 5: $378 (0.67) | 5: $378 (0.67) | 5: $378 (0.67) |
| AutoStrategy72 | ES | `s2` | $21 (0.28; 0.0% late) | 30 (40: 10.6% late) | 4: $78 (0.26) | 12: $174 (0.19) | 30: $367 (0.17) |
| Strategy36 | ES | `s2` | $15 (0.41; 1.0% late) | 50 (75: 22.2% late) | 20: $272 (0.39) | 30: $345 (0.34) | 40: $359 (0.27) |
| Strategy50 | ES | `s1b` | $22 (0.40; 0.2% late) | 50 (75: 22.3% late) | 5: $98 (0.36) | 20: $292 (0.27) | 50: $358 (0.14) |
| Strategy106_A_Enhanced | NQ | `s1b` | $66 (0.36; 0.0% late) | 75 (100: 22.5% late) | 2: $118 (0.33) | 6: $278 (0.26) | 10: $357 (0.20) |
| Strategy63c | ES | `s2` | $9 (0.79; 0.0% late) | 50 (75: 15.1% late) | 25: $189 (0.72) | 50: $351 (0.67) | 50: $351 (0.67) |
| Strategy41a | ES | `s1` | $23 (0.34; 0.0% late) | 25 (30: 10.0% late) | 15: $346 (0.35) | 15: $346 (0.35) | 15: $346 (0.35) |
| AutoStrategy78 | NQ | `s2` | $112 (0.75; 0.2% late) | 4 (5: 10.7% late) | 2: $207 (0.70) | 4: $343 (0.60) | 4: $343 (0.60) |
| Strategy48 | NQ | `s2` | $15 (0.40; 1.5% late) | 20 (25: 10.5% late) | 20: $337 (0.53) | 20: $337 (0.53) | 20: $337 (0.53) |
| Strategy83b | NQ | `s1b` | $58 (1.07; 0.0% late) | 6 (8: 15.6% late) | 6: $328 (1.04) | 6: $328 (1.04) | 6: $328 (1.04) |
| Strategy51 | NQ | `s1b` | $47 (0.63; 1.3% late) | 6 (8: 12.7% late) | 6: $321 (0.79) | 6: $321 (0.79) | 6: $321 (0.79) |
| Strategy56 | ES | `s2` | $40 (0.74; 0.0% late) | 10 (12: 12.5% late) | 3: $111 (0.68) | 10: $320 (0.59) | 10: $320 (0.59) |
| Strategy32 | ES | author's settings | $10 (0.18; 0.0% late) | 50 (75: 13.8% late) | 10: $95 (0.18) | 50: $318 (0.12) | 50: $318 (0.12) |
| Strategy2v2 | ES | `s2` | $15 (0.40; 0.0% late) | 25 (30: 11.4% late) | 12: $160 (0.37) | 25: $318 (0.35) | 25: $318 (0.35) |
| Strategy60a | NQ | `s2` | $88 (0.57; 3.2% late) | 6 (8: 13.3% late) | 2: $162 (0.52) | 5: $297 (0.38) | 6: $314 (0.34) |
| Strategy41a | NQ | `s1` | $61 (0.61; 0.0% late) | 5 (6 not priced) | 5: $311 (0.63) | 5: $311 (0.63) | 5: $311 (0.63) |
| AutoStrategy79 | NQ | `s2` | $39 (0.52; 0.0% late) | 8 (10: 19.0% late) | 8: $311 (0.52) | 8: $311 (0.52) | 8: $311 (0.52) |
| Strategy84filter | NQ | `s2` | $82 (0.83; 4.3% late) | 4 (5: 11.8% late) | 4: $306 (0.82) | 4: $306 (0.82) | 4: $306 (0.82) |
| Strategy52aRevised | NQ | `s1` | $43 (0.74; 1.9% late) | 8 (10: 11.8% late) | 6: $234 (0.67) | 8: $303 (0.65) | 8: $303 (0.65) |
| AutoStrategy94 | NQ | `s2` | $297 (0.30; 4.0% late) | 1 (2: 12.6% late) | 1: $297 (0.30) | 1: $297 (0.30) | 1: $297 (0.30) |
| AutoStrategy101 | ES | `s2` | $56 (0.67; 0.1% late) | 6 (8: 10.2% late) | 4: $202 (0.61) | 6: $295 (0.60) | 6: $295 (0.60) |
| Strategy6_B_Enhanced | ES | `s2h` | $32 (0.43; 0.0% late) | 30 (40: 14.8% late) | 2: $59 (0.40) | 10: $220 (0.30) | 20: $293 (0.20) |
| keyed 3 Enhanced (July) | NQ | `s2` | $76 (0.40; 0.8% late) | 6 (8: 15.8% late) | 2: $142 (0.37) | 5: $258 (0.27) | 6: $287 (0.25) |
| Strategy10 | NQ | `s1h` | $76 (0.48; 2.0% late) | 6 (8: 11.7% late) | 3: $205 (0.44) | 5: $264 (0.34) | 6: $280 (0.30) |
| AutoStrategy88 | NQ | `s1` | $115 (0.54; 1.5% late) | 3 (4: 13.9% late) | 2: $213 (0.52) | 3: $279 (0.47) | 3: $279 (0.47) |
| Strategy94v3 | ES | `s1` | $50 (0.75; 1.0% late) | 6 (8: 12.0% late) | 6: $274 (0.68) | 6: $274 (0.68) | 6: $274 (0.68) |
| Strategy3_A_Enhanced | ES | `s1h` | $37 (0.53; 0.0% late) | 100 (end of the ladder) | 2: $69 (0.50) | 8: $198 (0.36) | 25: $273 (0.16) |
| Strategy60a | ES | `s2` | $32 (0.36; 0.1% late) | 25 (30: 12.6% late) | 6: $180 (0.34) | 10: $247 (0.28) | 20: $269 (0.15) |
| Strategy3_C_Enhanced | ES | `s2` | $42 (0.41; 0.0% late) | 100 (end of the ladder) | 2: $79 (0.39) | 8: $230 (0.29) | 10: $266 (0.27) |
| Strategy49 | ES | `s2` | $21 (0.47; 0.2% late) | 12 (15: 12.3% late) | 12: $262 (0.50) | 12: $262 (0.50) | 12: $262 (0.50) |
| Strategy44_Enhanced | NQ | `s1` | $59 (0.95; 0.4% late) | 5 (6: 10.5% late) | 4: $215 (0.87) | 5: $261 (0.85) | 5: $261 (0.85) |
| AutoStrategy98 | ES | `s1b` | $24 (0.70; 0.0% late) | 12 (15: 13.9% late) | 12: $261 (0.64) | 12: $261 (0.64) | 12: $261 (0.64) |
| Strategy79 | NQ | `s2` | $87 (0.30; 4.8% late) | 4 (5: 10.2% late) | 3: $242 (0.29) | 4: $259 (0.24) | 4: $259 (0.24) |
| Strategy50 | NQ | `s1b` | $48 (0.46; 0.7% late) | 6 (8: 12.7% late) | 6: $259 (0.44) | 6: $259 (0.44) | 6: $259 (0.44) |
| Strategy50f1 | ES | `s2` | $15 (0.85; 0.0% late) | 20 (25: 12.0% late) | 15: $203 (0.77) | 20: $259 (0.74) | 20: $259 (0.74) |
| Strategy50a1 | NQ | `s1` | $46 (0.48; 1.4% late) | 6 (8: 13.3% late) | 6: $257 (0.45) | 6: $257 (0.45) | 6: $257 (0.45) |
| Strategy46e | NQ | `s2` | $52 (0.57; 0.7% late) | 5 (6: 10.2% late) | 5: $252 (0.65) | 5: $252 (0.65) | 5: $252 (0.65) |
| Strategy100 | NQ | `s2` | $49 (0.59; 0.0% late) | 10 (12: 13.2% late) | 3: $131 (0.54) | 6: $199 (0.42) | 10: $252 (0.33) |
| Strategy5 | NQ | `s1` | $36 (0.56; 0.6% late) | 8 (10: 16.5% late) | 3: $101 (0.52) | 8: $248 (0.48) | 8: $248 (0.48) |
| Strategy24 | NQ | `s1` | $96 (0.62; 0.6% late) | 3 (4 not priced) | 2: $176 (0.58) | 3: $247 (0.54) | 3: $247 (0.54) |
| Strategy9 | NQ | `s1` | $90 (0.49; 1.3% late) | 6 (8: 12.7% late) | 1: $90 (0.49) | 3: $188 (0.36) | 6: $245 (0.24) |
| Strategy52aRevised | ES | `s1` | $14 (0.53; 0.0% late) | 30 (40: 12.1% late) | 5: $63 (0.48) | 20: $192 (0.37) | 30: $237 (0.31) |
| Strategy49_A_Enhanced | NQ | `s2` | $38 (0.89; 0.0% late) | 6 (8: 14.3% late) | 6: $230 (0.91) | 6: $230 (0.91) | 6: $230 (0.91) |
| Strategy77c_A_Enhanced | NQ | `s2` | $45 (0.59; 0.0% late) | 6 (8: 13.3% late) | 4: $165 (0.55) | 6: $227 (0.51) | 6: $227 (0.51) |
| Strategy69 | ES | `s2` | $17 (0.57; 0.0% late) | 15 (20: 10.8% late) | 12: $178 (0.52) | 15: $220 (0.51) | 15: $220 (0.51) |
| keyed 4 Enhanced | NQ | `s1` | $40 (0.41; 0.0% late) | 6 (8: 14.0% late) | 6: $217 (0.38) | 6: $217 (0.38) | 6: $217 (0.38) |
| CHAuthorityVWAP_Simple_Fixed | ES | `s2a` | $10 (0.32; 0.2% late) | 30 (40: 10.2% late) | 12: $107 (0.30) | 30: $214 (0.24) | 30: $214 (0.24) |
| Strategy14_B_Enhanced | NQ | `s1h` | $13 (0.34; 0.0% late) | 100 (end of the ladder) | 10: $124 (0.33) | 25: $214 (0.27) | 25: $214 (0.27) |
| Strategy54_Enhanced | NQ | `s2` | $17 (0.75; 0.0% late) | 15 (20: 19.4% late) | 8: $122 (0.67) | 15: $208 (0.61) | 15: $208 (0.61) |
| Strategy62 | NQ | `s2` | $40 (0.64; 0.7% late) | 5 (6: 12.4% late) | 5: $206 (0.67) | 5: $206 (0.67) | 5: $206 (0.67) |
| Strategy49 | NQ | `s2` | $70 (0.84; 1.2% late) | 3 (4: 13.3% late) | 3: $206 (0.82) | 3: $206 (0.82) | 3: $206 (0.82) |
| Strategy14 | ES | `s2` | $10 (0.09; 0.0% late) | 50 (75: 19.1% late) | 3: $30 (0.08) | 6: $42 (0.06) | 30: $204 (0.06) |
| keyed 1 Enhanced | NQ | `s1h` | $55 (0.68; 0.5% late) | 4 (5: 12.2% late) | 3: $154 (0.63) | 4: $196 (0.60) | 4: $196 (0.60) |
| Manus | NQ | `s2` | $41 (0.74; 0.7% late) | 5 (6: 12.3% late) | 5: $191 (0.70) | 5: $191 (0.70) | 5: $191 (0.70) |
| Strategy77c_A_Enhanced | ES | `s2` | $15 (0.31; 0.0% late) | 40 (50: 13.0% late) | 6: $81 (0.28) | 15: $152 (0.21) | 30: $189 (0.13) |
| AutoStrategy79 | ES | `s2` | $28 (0.32; 0.0% late) | 8 (10 not priced) | 5: $124 (0.29) | 8: $187 (0.27) | 8: $187 (0.27) |
| keyed 2 Enhanced | ES | `s2` | $7 (0.86; 0.0% late) | 50 (75: 26.8% late) | 1: $7 (0.86) | 30: $132 (0.59) | 50: $186 (0.49) |
| AutoStrategy98 | NQ | `s1b` | $63 (0.96; 0.5% late) | 3 (4: 14.6% late) | 3: $184 (0.95) | 3: $184 (0.95) | 3: $184 (0.95) |
| Strategy61d | NQ | `s1` | $28 (0.54; 0.6% late) | 8 (10: 10.9% late) | 4: $104 (0.51) | 8: $181 (0.45) | 8: $181 (0.45) |
| Strategy42 | NQ | `s1b` | $38 (0.32; 0.4% late) | 5 (6: 10.1% late) | 5: $178 (0.31) | 5: $178 (0.31) | 5: $178 (0.31) |
| Strategy69a | NQ | `s2` | $31 (0.60; 3.2% late) | 5 (6: 10.4% late) | 5: $173 (0.67) | 5: $173 (0.67) | 5: $173 (0.67) |
| Strategy7202122 | NQ | `s2` | $74 (0.35; 1.2% late) | 6 (8: 14.3% late) | 2: $137 (0.33) | 3: $156 (0.25) | 4: $169 (0.21) |
| Strategy24 | ES | `s1` | $58 (0.76; 0.0% late) | 3 (4 not priced) | 3: $169 (0.74) | 3: $169 (0.74) | 3: $169 (0.74) |
| AutoStrategy93 | ES | `s1` | $59 (1.02; 0.0% late) | 3 (4 not priced) | 3: $168 (0.96) | 3: $168 (0.96) | 3: $168 (0.96) |
| AutoStrategy72 | NQ | `s2` | $63 (0.49; 0.7% late) | 3 (4: 11.7% late) | 2: $118 (0.46) | 3: $167 (0.44) | 3: $167 (0.44) |
| Strategy84filter | ES | `s2` | $20 (0.38; 0.0% late) | 15 (20: 10.8% late) | 4: $74 (0.35) | 10: $136 (0.26) | 15: $167 (0.21) |
| Strategy50d | NQ | `s2` | $29 (0.62; 2.1% late) | 6 (8: 10.3% late) | 6: $164 (0.58) | 6: $164 (0.58) | 6: $164 (0.58) |
| Strategy15c_Enhanced | NQ | `s2` | $27 (0.31; 1.3% late) | 6 (8: 16.1% late) | 6: $162 (0.31) | 6: $162 (0.31) | 6: $162 (0.31) |
| Strategy56 | NQ | `s2` | $53 (0.59; 0.3% late) | 3 (4: 12.5% late) | 3: $162 (0.62) | 3: $162 (0.62) | 3: $162 (0.62) |
| Strategy42_A_Enhanced | NQ | `s2` | $28 (0.51; 0.8% late) | 6 (8: 17.6% late) | 6: $161 (0.48) | 6: $161 (0.48) | 6: $161 (0.48) |
| Strategy2v2 | NQ | `s2` | $36 (0.50; 0.2% late) | 4 (5: 10.4% late) | 4: $160 (0.57) | 4: $160 (0.57) | 4: $160 (0.57) |
| Strategy6_A_Enhanced | NQ | `s2` | $34 (0.60; 0.5% late) | 6 (8: 15.6% late) | 3: $96 (0.56) | 6: $158 (0.47) | 6: $158 (0.47) |
| Strategy50i | NQ | `s1` | $28 (0.65; 1.2% late) | 6 (8: 11.0% late) | 6: $155 (0.61) | 6: $155 (0.61) | 6: $155 (0.61) |
| Strategy50i | ES | `s1` | $6 (0.28; 0.0% late) | 50 (75: 19.5% late) | 15: $82 (0.25) | 30: $133 (0.20) | 50: $154 (0.14) |
| Strategy59 | ES | `s2` | $8 (0.17; 0.0% late) | 50 (75: 23.9% late) | 3: $23 (0.16) | 25: $146 (0.12) | 30: $153 (0.11) |
| AutoStrategy76 | NQ | `s1` | $40 (0.25; 0.6% late) | 3 (4 not priced) | 3: $147 (0.30) | 3: $147 (0.30) | 3: $147 (0.30) |
| AutoStrategy101 | NQ | `s2` | $138 (0.95; 1.4% late) | 1 (2: 10.7% late) | 1: $138 (0.95) | 1: $138 (0.95) | 1: $138 (0.95) |
| Strategy3 | ES | `s1b` | $34 (0.23; 0.2% late) | 6 (8 not priced) | 2: $64 (0.22) | 5: $114 (0.15) | 6: $131 (0.15) |
| keyed 112 | ES | `s2` | $9 (0.56; 0.0% late) | 20 (25: 10.4% late) | 10: $73 (0.52) | 20: $130 (0.46) | 20: $130 (0.46) |
| Strategy47_C_Enhanced | ES | `s2` | $7 (0.52; 0.3% late) | 30 (40: 12.0% late) | 10: $59 (0.48) | 25: $113 (0.37) | 30: $122 (0.33) |
| Strategy5_A_Enhanced | ES | `s2h` | $7 (0.58; 0.0% late) | 30 (40: 12.5% late) | 4: $25 (0.54) | 30: $119 (0.40) | 30: $119 (0.40) |
| AutoStrategy67 | ES | `s1b` | $30 (0.40; 0.1% late) | 5 (6 not priced) | 3: $79 (0.36) | 5: $118 (0.33) | 5: $118 (0.33) |
| AutoStrategy63 | NQ | `s2` | $14 (0.25; 2.0% late) | 6 (8: 12.6% late) | 6: $113 (0.36) | 6: $113 (0.36) | 6: $113 (0.36) |
| Strategy69 | NQ | `s2` | $23 (0.41; 1.6% late) | 6 (8: 11.9% late) | 2: $42 (0.37) | 6: $111 (0.35) | 6: $111 (0.35) |
| Strategy63h | ES | author's settings | $4 (0.46; 0.0% late) | 30 (40: 14.7% late) | 30: $108 (0.46) | 30: $108 (0.46) | 30: $108 (0.46) |
| Strategy64c | ES | `s2` | $6 (0.30; 0.0% late) | 15 (20: 14.2% late) | 15: $102 (0.32) | 15: $102 (0.32) | 15: $102 (0.32) |
| Strategy95 | ES | `s1` | $32 (0.55; 0.0% late) | 3 (4 not priced) | 3: $98 (0.55) | 3: $98 (0.55) | 3: $98 (0.55) |
| AutoStrategy67 | NQ | `s1b` | $48 (0.36; 0.8% late) | 2 (3: 10.8% late) | 2: $92 (0.35) | 2: $92 (0.35) | 2: $92 (0.35) |
| Strategy10 | ES | `s1h` | $20 (0.24; 0.1% late) | 30 (40: 12.1% late) | 4: $73 (0.22) | 6: $89 (0.18) | 8: $90 (0.13) |
| AutoStrategy63 | ES | `s2` | $10 (0.17; 0.0% late) | 50 (75: 12.7% late) | 8: $73 (0.16) | 12: $86 (0.13) | 15: $89 (0.11) |
| Strategy82 | NQ | `s2` | $43 (0.92; 3.5% late) | 2 (3: 12.5% late) | 2: $89 (0.95) | 2: $89 (0.95) | 2: $89 (0.95) |
| keyed 120b (June) | ES | `s1h` | $12 (0.18; 0.0% late) | 40 (50: 11.3% late) | 3: $32 (0.17) | 8: $66 (0.13) | 20: $89 (0.07) |
| Claude37 | NQ | `s2` | $30 (0.46; 0.0% late) | 3 (4 not priced) | 3: $88 (0.45) | 3: $88 (0.45) | 3: $88 (0.45) |
| Strategy63c | NQ | `s2` | $16 (0.73; 0.0% late) | 8 (10: 12.2% late) | 2: $29 (0.67) | 8: $87 (0.52) | 8: $87 (0.52) |
| AutoStrategy99_Enhanced | ES | `s2` | $3 (0.60; 0.0% late) | 40 (50: 17.9% late) | 8: $24 (0.55) | 40: $86 (0.41) | 40: $86 (0.41) |
| Strategy45 | NQ | `s2` | $16 (0.22; 0.0% late) | 5 (6: 10.8% late) | 5: $85 (0.23) | 5: $85 (0.23) | 5: $85 (0.23) |
| Strategy63g | ES | `s2` | $4 (0.41; 0.0% late) | 20 (25: 14.1% late) | 20: $85 (0.49) | 20: $85 (0.49) | 20: $85 (0.49) |
| Strategy50f1 | NQ | `s2` | $20 (0.65; 2.6% late) | 4 (5: 10.4% late) | 4: $81 (0.68) | 4: $81 (0.68) | 4: $81 (0.68) |
| Strategy6_A_Enhanced | ES | `s2` | $7 (0.29; 0.0% late) | 50 (75: 31.2% late) | 8: $55 (0.27) | 15: $74 (0.20) | 20: $80 (0.16) |
| Strategy57 | ES | `s2` | $11 (0.41; 0.6% late) | 10 (12: 11.2% late) | 4: $38 (0.38) | 10: $79 (0.32) | 10: $79 (0.32) |
| Strategy48c | NQ | `s2` | $11 (0.40; 2.2% late) | 20 (25: 10.4% late) | 6: $63 (0.41) | 15: $78 (0.27) | 15: $78 (0.27) |
| Strategy106_B_Enhanced | NQ | `s2` | $33 (0.42; 3.8% late) | 4 (5: 12.0% late) | 2: $61 (0.40) | 3: $69 (0.31) | 3: $69 (0.31) |
| keyed 131 | NQ | `s2` | $24 (0.52; 1.1% late) | 8 (10: 10.5% late) | 1: $24 (0.52) | 3: $51 (0.37) | 5: $66 (0.30) |
| Strategy64c | NQ | `s2` | $19 (0.46; 1.8% late) | 3 (4: 14.3% late) | 3: $66 (0.52) | 3: $66 (0.52) | 3: $66 (0.52) |
| Strategy36 | NQ | `s2` | $16 (0.23; 0.6% late) | 6 (8: 13.0% late) | 2: $29 (0.21) | 5: $56 (0.17) | 6: $61 (0.15) |
| Strategy108v2_A_Enhanced | NQ | `s2` | $6 (0.25; 0.0% late) | 10 (12: 10.2% late) | 10: $58 (0.25) | 10: $58 (0.25) | 10: $58 (0.25) |
| Strategy61a | NQ | author's settings | $9 (0.41; 3.7% late) | 6 (8: 11.1% late) | 6: $57 (0.43) | 6: $57 (0.43) | 6: $57 (0.43) |
| keyed 1 Enhanced | ES | `s1h` | $14 (0.32; 0.0% late) | 15 (20: 13.2% late) | 2: $25 (0.30) | 5: $46 (0.22) | 12: $56 (0.12) |
| Strategy87 | NQ | author's settings | $15 (0.82; 1.7% late) | 4 (5: 10.3% late) | 4: $56 (0.78) | 4: $56 (0.78) | 4: $56 (0.78) |
| Strategy90 | ES | `s1` | $6 (0.20; 0.0% late) | 50 (75: 19.4% late) | 2: $12 (0.19) | 8: $37 (0.14) | 15: $56 (0.12) |
| Strategy100 | ES | `s2` | $10 (0.23; 0.0% late) | 50 (75: 23.2% late) | 2: $21 (0.24) | 6: $42 (0.16) | 10: $54 (0.13) |
| Strategy108v2_A_Enhanced | ES | `s2` | $2 (0.16; 0.0% late) | 50 (75: 14.3% late) | 30: $48 (0.17) | 50: $52 (0.11) | 50: $52 (0.11) |
| Strategy57 | NQ | `s2` | $50 (0.92; 8.3% late) | 1 (2: 10.2% late) | 1: $50 (0.92) | 1: $50 (0.92) | 1: $50 (0.92) |
| GROK3 | NQ | `s2` | $9 (0.73; 0.0% late) | 8 (10: 14.9% late) | 3: $24 (0.66) | 8: $49 (0.51) | 8: $49 (0.51) |
| keyed 3 Enhanced (July) | ES | `s2` | $25 (0.23; 0.0% late) | 50 (75: 28.1% late) | 1: $25 (0.23) | 2: $39 (0.18) | 4: $48 (0.11) |
| Strategy14_B_Enhanced | ES | `s1h` | $5 (0.20; 0.0% late) | 100 (end of the ladder) | 4: $18 (0.19) | 10: $36 (0.15) | 20: $44 (0.09) |
| keyed 134 | ES | `s1c` | $12 (0.35; 0.0% late) | 100 (end of the ladder) | 2: $22 (0.33) | 4: $33 (0.25) | 6: $42 (0.22) |
| Strategy50g1 | ES | `s2` | $3 (0.15; 0.0% late) | 30 (40: 12.9% late) | 2: $6 (0.14) | 10: $24 (0.11) | 30: $41 (0.06) |
| Strategy53 | NQ | `s1b` | $15 (0.40; 1.0% late) | 3 (4: 10.6% late) | 2: $30 (0.41) | 3: $39 (0.35) | 3: $39 (0.35) |
| Strategy69a | ES | `s2` | $3 (0.11; 0.0% late) | 25 (30: 14.1% late) | 4: $11 (0.10) | 15: $32 (0.08) | 20: $38 (0.07) |
| Strategy90 | NQ | `s1` | $14 (0.25; 0.0% late) | 6 (8: 12.8% late) | 2: $27 (0.24) | 4: $37 (0.17) | 4: $37 (0.17) |
| Strategy46c | NQ | `s2` | $17 (0.87; 2.4% late) | 2 (3: 11.9% late) | 2: $33 (0.87) | 2: $33 (0.87) | 2: $33 (0.87) |
| keyed 112 | NQ | `s2` | $5 (0.15; 0.0% late) | 4 (5: 12.0% late) | 4: $33 (0.28) | 4: $33 (0.28) | 4: $33 (0.28) |
| Strategy82 | ES | `s2` | $3 (0.13; 0.3% late) | 8 (10: 10.6% late) | 8: $32 (0.16) | 8: $32 (0.16) | 8: $32 (0.16) |
| Strategy5_A_Enhanced | NQ | `s2h` | $11 (0.48; 0.7% late) | 8 (10: 14.1% late) | 1: $11 (0.48) | 2: $16 (0.37) | 8: $30 (0.20) |
| keyed 130 | NQ | `s2` | $8 (0.54; 0.5% late) | 6 (8: 10.6% late) | 1: $8 (0.54) | 5: $28 (0.40) | 6: $30 (0.36) |
| Strategy14_A_Enhanced | ES | `s2h` | $5 (0.39; 0.5% late) | 6 (8: 11.4% late) | 6: $30 (0.36) | 6: $30 (0.36) | 6: $30 (0.36) |
| Strategy62a | ES | `s2` | $6 (0.56; 0.0% late) | 6 (8: 11.2% late) | 5: $25 (0.51) | 6: $29 (0.49) | 6: $29 (0.49) |
| Strategy108 | NQ | `s2` | $28 (0.17; 5.2% late) | 1 (2: 20.6% late) | 1: $28 (0.17) | 1: $28 (0.17) | 1: $28 (0.17) |
| Strategy63f | ES | `s1` | $1 (0.10; 0.0% late) | 20 (25: 14.6% late) | 20: $26 (0.24) | 20: $26 (0.24) | 20: $26 (0.24) |
| Claude37 | ES | `s2` | $8 (0.21; 0.0% late) | 3 (4 not priced) | 3: $25 (0.23) | 3: $25 (0.23) | 3: $25 (0.23) |
| Strategy63b | NQ | `s1` | $1 (0.15; 2.8% late) | 10 (12: 11.4% late) | 10: $22 (0.31) | 10: $22 (0.31) | 10: $22 (0.31) |
| Strategy41 | ES | `s2` | $6 (0.38; 0.0% late) | 3 (4: 14.9% late) | 3: $20 (0.42) | 3: $20 (0.42) | 3: $20 (0.42) |
| Strategy42_B_Enhanced | ES | `s1h` | $1 (0.14; 0.5% late) | 15 (20: 10.1% late) | 15: $19 (0.17) | 15: $19 (0.17) | 15: $19 (0.17) |
| Strategy63a | ES | `s2` | $1 (0.29; 0.0% late) | 20 (25: 13.1% late) | 20: $19 (0.49) | 20: $19 (0.49) | 20: $19 (0.49) |
| keyed 2 Enhanced | NQ | `s2` | $6 (0.33; 0.2% late) | 6 (8: 11.7% late) | 1: $6 (0.33) | 3: $12 (0.22) | 6: $18 (0.17) |
| Strategy2 | ES | `s1b` | $7 (0.09; 0.1% late) | 50 (75: 20.3% late) | 1: $7 (0.09) | 4: $18 (0.06) | 4: $18 (0.06) |
| Strategy62a | NQ | `s2` | $9 (0.39; 0.6% late) | 2 (3: 10.1% late) | 2: $18 (0.40) | 2: $18 (0.40) | 2: $18 (0.40) |
| Strategy0_A_Enhanced | ES | `s2` | $4 (0.43; 0.0% late) | 6 (8: 17.6% late) | 3: $11 (0.40) | 6: $18 (0.32) | 6: $18 (0.32) |
| Strategy63g | NQ | `s2` | $4 (0.21; 0.5% late) | 4 (5: 14.0% late) | 4: $17 (0.23) | 4: $17 (0.23) | 4: $17 (0.23) |
| Strategy42_B_Enhanced | NQ | `s1h` | $6 (0.40; 2.7% late) | 3 (4: 10.4% late) | 3: $16 (0.39) | 3: $16 (0.39) | 3: $16 (0.39) |
| CHAuthorityVWAP_Touch | NQ | `s2` | $9 (0.70; 0.0% late) | 100 (end of the ladder) | 1: $9 (0.70) | 2: $12 (0.48) | 6: $16 (0.22) |
| Strategy63a | NQ | `s2` | $2 (0.42; 0.8% late) | 6 (8: 13.1% late) | 6: $15 (0.48) | 6: $15 (0.48) | 6: $15 (0.48) |
| Strategy47_C_Enhanced | NQ | `s2` | $3 (0.09; 0.7% late) | 6 (8: 12.7% late) | 1: $3 (0.09) | 1: $3 (0.09) | 6: $14 (0.08) |
| Strategy252 | NQ | `s2` | −$0 (-0.01; 0.1% late) | 30 (40: 12.8% late) | none | none | 6: $13 (0.09) |
| Strategy63e | NQ | `s2` | $4 (0.47; 1.2% late) | 5 (6: 10.5% late) | 2: $8 (0.45) | 5: $13 (0.31) | 5: $13 (0.31) |
| Strategy41 | NQ | `s2` | $12 (0.38; 4.4% late) | 1 (2: 34.3% late) | 1: $12 (0.38) | 1: $12 (0.38) | 1: $12 (0.38) |
| Strategy87 | ES | author's settings | $3 (0.25; 0.0% late) | 25 (30: 12.1% late) | 3: $8 (0.24) | 4: $8 (0.20) | 15: $12 (0.08) |
| Strategy63h | NQ | author's settings | $2 (0.74; 0.0% late) | 4 (5: 12.5% late) | 4: $8 (0.69) | 4: $8 (0.69) | 4: $8 (0.69) |
| Strategy0_A_Enhanced | NQ | `s2` | $8 (0.49; 2.2% late) | 1 (2: 16.0% late) | 1: $8 (0.49) | 1: $8 (0.49) | 1: $8 (0.49) |
| Strategy69v2 | ES | `s1b` | $1 (0.28; 0.0% late) | 6 (8: 12.3% late) | 6: $7 (0.27) | 6: $7 (0.27) | 6: $7 (0.27) |
| Strategy78c1unlocked | ES | `s2` | $1 (0.44; 0.0% late) | 5 (6: 11.6% late) | 5: $7 (0.47) | 5: $7 (0.47) | 5: $7 (0.47) |
| Strategy50c1rev | ES | `s1b` | $2 (0.08; 0.0% late) | 30 (40: 13.7% late) | 4: $7 (0.09) | 4: $7 (0.09) | 4: $7 (0.09) |
| Strategy94 | ES | `s2` | $0 (0.04; 0.6% late) | 4 (5: 11.0% late) | 4: $7 (0.21) | 4: $7 (0.21) | 4: $7 (0.21) |
| Stddev | NQ | `s2` | $6 (0.69; 2.1% late) | 1 (2: 14.1% late) | 1: $6 (0.69) | 1: $6 (0.69) | 1: $6 (0.69) |
| Strategy54_Enhanced | ES | `s2` | $2 (0.16; 0.0% late) | 50 (75: 11.0% late) | 1: $2 (0.16) | 1: $2 (0.16) | 8: $6 (0.07) |
| Strategy106_A_Enhanced | ES | `s1b` | $6 (0.06; 0.0% late) | 100 (end of the ladder) | 1: $6 (0.06) | 1: $6 (0.06) | 1: $6 (0.06) |
| Strategy50g1 | NQ | `s2` | $1 (0.02; 1.8% late) | 8 (10: 13.8% late) | 3: $5 (0.04) | 3: $5 (0.04) | 3: $5 (0.04) |
| AIStrategy6ShortandLong | ES | `s1b` | $5 (0.06; 0.0% late) | 5 (6 not priced) | 1: $5 (0.06) | 1: $5 (0.06) | 1: $5 (0.06) |
| GROK3 | ES | `s2` | −$0 (-0.02; 0.0% late) | 30 (40: 10.3% late) | none | none | 10: $5 (0.09) |
| Strategy63f | NQ | `s1` | $0 (0.05; 3.4% late) | 5 (6: 11.0% late) | 5: $5 (0.10) | 5: $5 (0.10) | 5: $5 (0.10) |
| AutoStrategy99_Enhanced | NQ | `s2` | $2 (0.22; 1.5% late) | 3 (4: 15.6% late) | 1: $2 (0.22) | 2: $4 (0.18) | 3: $5 (0.15) |
| Strategy31 | ES | `s1b` | −$0 (-0.00; 0.0% late) | 30 (40: 11.5% late) | none | none | 2: $4 (0.02) |
| Strategy41_Enhanced | NQ | `s2h` | $4 (0.44; 4.3% late) | 1 (2: 10.6% late) | 1: $4 (0.44) | 1: $4 (0.44) | 1: $4 (0.44) |
| Strategy63d | NQ | `s2` | $0 (0.05; 0.0% late) | 12 (15: 10.7% late) | 6: $3 (0.12) | 6: $3 (0.12) | 6: $3 (0.12) |
| keyed 101v2 | NQ | `s2` | $3 (0.30; 0.0% late) | 15 (20: 14.0% late) | 1: $3 (0.30) | 1: $3 (0.30) | 1: $3 (0.30) |
| Strategy94_Enhanced | NQ | `s2` | $3 (0.26; 6.9% late) | 1 (2: 21.7% late) | 1: $3 (0.26) | 1: $3 (0.26) | 1: $3 (0.26) |
| CHAuthorityVWAP_Retest_v2 | NQ | `s2` | $3 (0.03; 1.2% late) | 8 (10: 12.0% late) | 1: $3 (0.03) | 1: $3 (0.03) | 1: $3 (0.03) |
| Strategy78scalper2 | ES | `s2` | $1 (0.25; 1.2% late) | 2 (3: 11.4% late) | 2: $2 (0.31) | 2: $2 (0.31) | 2: $2 (0.31) |
| Strategy67min17 | NQ | `s2` | $2 (0.37; 4.7% late) | 1 (2: 11.9% late) | 1: $2 (0.37) | 1: $2 (0.37) | 1: $2 (0.37) |
| Strategy104_Enhanced | NQ | `s2h` | $0 (0.01; 1.3% late) | 8 (10: 10.6% late) | 2: $2 (0.04) | 2: $2 (0.04) | 2: $2 (0.04) |
| Strategy63d | ES | `s2` | −$1 (-0.21; 0.0% late) | 50 (75: 15.7% late) | none | none | 20: $2 (0.02) |
| Strategy0_B_Enhanced | NQ | `s2` | $1 (0.20; 6.9% late) | 1 (2: 33.8% late) | 1: $1 (0.20) | 1: $1 (0.20) | 1: $1 (0.20) |
| Strategy67min15 | NQ | `s1` | $1 (0.22; 4.7% late) | 1 (2: 11.7% late) | 1: $1 (0.22) | 1: $1 (0.22) | 1: $1 (0.22) |
| keyed 130 | ES | `s2` | $1 (0.11; 0.0% late) | 50 (75: 37.3% late) | 1: $1 (0.11) | 2: $1 (0.08) | 2: $1 (0.08) |
| Strategy104_Enhanced | ES | `s2h` | $0 (0.08; 0.0% late) | 30 (40: 12.2% late) | 2: $1 (0.08) | 2: $1 (0.08) | 2: $1 (0.08) |
| Strategy67min12 | NQ | `s2` | $1 (0.04; 1.7% late) | 1 (2: 10.2% late) | 1: $1 (0.04) | 1: $1 (0.04) | 1: $1 (0.04) |
| Strategy67min16 | NQ | `s2` | $1 (0.13; 7.8% late) | 1 (2: 15.6% late) | 1: $1 (0.13) | 1: $1 (0.13) | 1: $1 (0.13) |
| Strategy63e | ES | `s2` | −$0 (-0.01; 0.6% late) | 20 (25: 11.0% late) | none | none | 4: $1 (0.03) |
| keyed 133 | NQ | `s2` | $0 (0.09; 0.0% late) | 10 (12: 10.1% late) | 1: $0 (0.09) | 1: $0 (0.09) | 1: $0 (0.09) |
| Strategy3v2 | NQ | `s2` | $0 (0.04; 1.3% late) | 2 (3: 12.7% late) | 1: $0 (0.04) | 1: $0 (0.04) | 1: $0 (0.04) |
| Strategy0 | ES | author's settings | $0 (0.03; 0.0% late) | 20 (25: 20.0% late) | 1: $0 (0.03) | 1: $0 (0.03) | 3: $0 (0.02) |
| AutoStrategy97 | NQ | `s2` | not priced | none (1 not priced) | none | none | none |
| AutoStrategy97 | ES | `s2` | not priced | none (1 not priced) | none | none | none |
| Blockbaby2 | NQ | `s1h` | −$11 (-0.38; 1.5% late) | 2 (3: 13.8% late) | none | none | none |
| Blockbaby2 | ES | `s1h` | −$8 (-0.73; 0.0% late) | 6 (8: 12.3% late) | none | none | none |
| CHAuthorityVWAP_Retest_v2 | ES | `s2` | −$28 (-0.67; 0.0% late) | 30 (40: 10.5% late) | none | none | none |
| CHAuthorityVWAP_Touch | ES | `s2` | −$0 (-0.01; 0.0% late) | 100 (end of the ladder) | none | none | none |
| ContinuationStrategy | NQ | `s2` | −$39 (-0.33; 0.1% late) | 5 (6: 11.8% late) | none | none | none |
| ContinuationStrategy | ES | `s2` | not priced | none (1 not priced) | none | none | none |
| LivermoreStrategy | NQ | author's settings | not priced | none (1 not priced) | none | none | none |
| LivermoreStrategy | ES | author's settings | not priced | none (1 not priced) | none | none | none |
| OpenAI03 | NQ | `s2` | −$7 (-0.29; 0.3% late) | 5 (6: 12.5% late) | none | none | none |
| OpenAI03 | ES | `s2` | −$5 (-0.37; 0.0% late) | 40 (50: 11.9% late) | none | none | none |
| OpenAI04Reversed | NQ | `s2` | −$27 (-0.29; 0.2% late) | 8 (10: 16.5% late) | none | none | none |
| OpenAI04Reversed | ES | `s2` | −$17 (-0.30; 0.0% late) | 50 (75: 17.9% late) | none | none | none |
| Stddev | ES | `s2` | −$2 (-0.40; 0.0% late) | 5 (6: 12.5% late) | none | none | none |
| Strategy0_B_Enhanced | ES | `s2` | −$2 (-0.47; 0.0% late) | 3 (4: 10.6% late) | none | none | none |
| Strategy1 | ES | `s1` | −$25 (-0.26; 0.1% late) | 8 (10 not priced) | none | none | none |
| Strategy101 | NQ | `s1b` | −$0 (-0.09; 0.0% late) | 10 (12: 10.5% late) | none | none | none |
| Strategy101 | ES | `s1b` | −$1 (-0.33; 0.0% late) | 50 (75: 16.2% late) | none | none | none |
| Strategy103TheDog | NQ | `s1` | not priced | none (1 not priced) | none | none | none |
| Strategy103TheDog | ES | `s1` | not priced | none (1 not priced) | none | none | none |
| Strategy104DualHMM | ES | author's settings | −$2 (-0.76; 0.0% late) | 10 (12: 10.3% late) | none | none | none |
| Strategy105TheCat | NQ | `s2` | $22 (0.39; 15.5% late) | none (1: 15.5% late) | none | none | none |
| Strategy105TheCat | ES | `s2` | −$8 (-0.25; 3.2% late) | 2 (3: 12.3% late) | none | none | none |
| Strategy106 | NQ | `s2` | not priced | none (1 not priced) | none | none | none |
| Strategy106 | ES | `s2` | not priced | none (1 not priced) | none | none | none |
| Strategy106_B_Enhanced | ES | `s2` | −$34 (-0.82; 0.2% late) | 15 (20: 12.6% late) | none | none | none |
| Strategy108v2_B_Enhanced | NQ | author's settings | −$6 (-0.40; 13.4% late) | none (1: 13.4% late) | none | none | none |
| Strategy108v2_B_Enhanced | ES | author's settings | −$2 (-0.14; 0.0% late) | 3 (4: 10.9% late) | none | none | none |
| Strategy12 | ES | `s2` | −$69 (-0.45; 0.0% late) | 50 (75: 17.2% late) | none | none | none |
| Strategy14_A_Enhanced | NQ | `s2h` | $12 (0.45; 29.1% late) | none (1: 29.1% late) | none | none | none |
| Strategy23 | NQ | `s2` | −$18 (-0.23; 0.9% late) | 12 (15: 13.3% late) | none | none | none |
| Strategy251 | NQ | `s2` | −$5 (-0.24; 0.2% late) | 75 (100: 15.7% late) | none | none | none |
| Strategy251 | ES | `s2` | −$7 (-0.54; 0.0% late) | 100 (end of the ladder) | none | none | none |
| Strategy252 | ES | `s2` | −$8 (-0.53; 0.0% late) | 100 (end of the ladder) | none | none | none |
| Strategy41_Enhanced | ES | `s2h` | −$1 (-0.20; 0.0% late) | 10 (12: 11.3% late) | none | none | none |
| Strategy44_Enhanced | ES | `s1` | not priced | none (1 not priced) | none | none | none |
| Strategy47 | NQ | `s2` | −$3 (-0.06; 1.1% late) | 6 (8: 11.8% late) | none | none | none |
| Strategy47_A_Enhanced | NQ | `s2` | −$0 (-0.01; 2.8% late) | 5 (6: 10.3% late) | none | none | none |
| Strategy47_A_Enhanced | ES | `s2` | −$2 (-0.22; 0.0% late) | 40 (50: 10.4% late) | none | none | none |
| Strategy47_B_Enhanced | NQ | author's settings | −$1 (-0.34; 0.0% late) | 6 (8: 12.5% late) | none | none | none |
| Strategy47_B_Enhanced | ES | author's settings | −$0 (-0.19; 0.0% late) | 40 (50: 14.3% late) | none | none | none |
| Strategy48 | ES | `s2` | −$9 (-0.53; 0.0% late) | 100 (end of the ladder) | none | none | none |
| Strategy48a | NQ | `s1b` | −$2 (-0.03; 4.2% late) | 1 (2: 14.9% late) | none | none | none |
| Strategy48a | ES | `s1b` | −$23 (-0.78; 0.1% late) | 6 (8: 10.6% late) | none | none | none |
| Strategy48c | ES | `s2` | −$4 (-0.41; 0.2% late) | 75 (100: 10.3% late) | none | none | none |
| Strategy48d | NQ | `s1b` | −$2 (-0.03; 4.2% late) | 1 (2: 14.9% late) | none | none | none |
| Strategy48d | ES | `s1b` | −$23 (-0.78; 0.1% late) | 6 (8: 10.6% late) | none | none | none |
| Strategy49_B_Enhanced | NQ | `s1h` | −$3 (-0.22; 25.0% late) | none (1: 25.0% late) | none | none | none |
| Strategy49_B_Enhanced | ES | `s1h` | −$0 (-0.00; 1.0% late) | 6 (8: 15.4% late) | none | none | none |
| Strategy5 | ES | `s1` | not priced | none (1 not priced) | none | none | none |
| Strategy50c1rev | NQ | `s1b` | not priced | none (1 not priced) | none | none | none |
| Strategy53 | ES | `s1b` | −$1 (-0.04; 0.0% late) | 15 (20: 11.2% late) | none | none | none |
| Strategy56c | NQ | `s1b` | not priced | none (1 not priced) | none | none | none |
| Strategy56c | ES | `s1b` | −$9 (-0.14; 0.1% late) | 20 (25: 11.3% late) | none | none | none |
| Strategy61d | ES | `s1` | −$2 (-0.08; 0.0% late) | 3 (4 not priced) | none | none | none |
| Strategy63b | ES | `s1` | −$2 (-0.23; 0.0% late) | 50 (75: 19.0% late) | none | none | none |
| Strategy64b | NQ | author's settings | −$8 (-0.59; 2.0% late) | 1 (2: 10.2% late) | none | none | none |
| Strategy64b | ES | author's settings | −$1 (-0.05; 0.0% late) | 12 (15: 14.2% late) | none | none | none |
| Strategy67min13 | NQ | `s2` | not priced | none (1 not priced) | none | none | none |
| Strategy67min13 | ES | `s2` | not priced | none (1 not priced) | none | none | none |
| Strategy67min14 | NQ | `s1b` | −$1 (-0.08; 3.7% late) | 2 (3: 17.3% late) | none | none | none |
| Strategy69v2 | NQ | `s1b` | −$2 (-0.19; 1.6% late) | 1 (2: 11.9% late) | none | none | none |
| Strategy732019to2020 | NQ | `s1` | not priced | none (1 not priced) | none | none | none |
| Strategy732019to2020 | ES | `s1` | not priced | none (1 not priced) | none | none | none |
| Strategy732023to2024 | NQ | `s1b` | not priced | none (1 not priced) | none | none | none |
| Strategy732023to2024 | ES | `s1b` | not priced | none (1 not priced) | none | none | none |
| Strategy732023to2024v3 | NQ | `s1` | $278 (0.17; 28.2% late) | none (1: 28.2% late) | none | none | none |
| Strategy78c1unlocked | NQ | `s2` | −$1 (-0.14; 7.5% late) | 1 (2: 24.5% late) | none | none | none |
| Strategy78scalper2 | NQ | `s2` | not priced | none (1 not priced) | none | none | none |
| Strategy79 | ES | `s2` | −$36 (-0.22; 0.1% late) | 20 (25: 11.1% late) | none | none | none |
| Strategy92 | NQ | `s2` | −$0 (-0.00; 0.3% late) | 8 (10: 15.3% late) | none | none | none |
| Strategy92 | ES | `s2` | −$14 (-0.44; 0.0% late) | 50 (75: 17.3% late) | none | none | none |
| Strategy94 | NQ | `s2` | −$1 (-0.09; 5.0% late) | 1 (2: 18.5% late) | none | none | none |
| Strategy94_Enhanced | ES | `s2` | −$0 (-0.09; 1.5% late) | 4 (5: 13.7% late) | none | none | none |
| Strategy94v2 | NQ | `s2` | −$14 (-0.50; 6.3% late) | 1 (2: 18.3% late) | none | none | none |
| Strategy94v2 | ES | `s2` | −$6 (-0.50; 1.5% late) | 3 (4: 10.1% late) | none | none | none |
| Strategy94v3 | NQ | `s1` | $90 (0.73; 10.5% late) | none (1: 10.5% late) | none | none | none |
| Strategy96NQ | NQ | author's settings | $43 (0.61; 12.5% late) | none (1: 12.5% late) | none | none | none |
| VWAPROC_ADXStrategy | NQ | author's settings | −$1 (-0.24; 0.0% late) | 8 (10: 14.3% late) | none | none | none |
| VWAPROC_ADXStrategy | ES | author's settings | −$3 (-0.36; 0.0% late) | 15 (20: 25.0% late) | none | none | none |
| WyckoffStrategy | NQ | `s2` | −$16 (-0.78; 0.6% late) | 4 (5: 11.0% late) | none | none | none |
| WyckoffStrategy | ES | `s2` | −$5 (-0.60; 0.0% late) | 12 (15: 10.0% late) | none | none | none |
| keyed 159 | ES | `s2c` | −$17 (-0.45; 0.0% late) | 100 (end of the ladder) | none | none | none |
| keyed 210A | ES | `s2` | −$8 (-0.12; 0.0% late) | 50 (75: 26.3% late) | none | none | none |
| keyed 5 Enhanced | NQ | `s1b` | not priced | none (1 not priced) | none | none | none |
| keyed 5 Enhanced | ES | `s1b` | not priced | none (1 not priced) | none | none | none |
| keyed 210B | ES | `s2` | −$8 (-0.09; 0.0% late) | 50 (75: 22.9% late) | none | none | none |
| keyed 4 Enhanced | ES | `s1` | −$4 (-0.08; 0.3% late) | 50 (75: 23.9% late) | none | none | none |
| keyed 4455 | NQ | `s1` | $1 (0.02; 11.1% late) | none (1: 11.1% late) | none | none | none |
| keyed 4455 | ES | `s1` | −$4 (-0.23; 0.0% late) | 2 (3: 20.1% late) | none | none | none |
| keyed 133 | ES | `s2` | −$2 (-0.86; 0.0% late) | 50 (75: 17.2% late) | none | none | none |
| keyed 101v2 | ES | `s2` | −$0 (-0.02; 0.0% late) | 50 (75: 19.2% late) | none | none | none |
| keyed 3 Enhanced (February) | NQ | `s1` | −$9 (-0.17; 0.4% late) | 2 (3: 16.7% late) | none | none | none |
| keyed 3 Enhanced (February) | ES | `s1` | −$37 (-1.37; 0.0% late) | 8 (10: 14.0% late) | none | none | none |
| keyed 131 | ES | `s2` | −$7 (-0.28; 0.0% late) | 50 (75: 13.2% late) | none | none | none |
| keyed 120b (June) | NQ | `s1h` | not priced | none (1 not priced) | none | none | none |
| keyed 120c (June) | NQ | `s1` | −$44 (-0.26; 1.6% late) | 5 (6: 13.0% late) | none | none | none |
| keyed 120c (June) | ES | `s1` | −$15 (-0.15; 0.1% late) | 30 (40: 10.6% late) | none | none | none |

The single pages of the author's classes (linked from the [README](README.md) and the [catalogue](../CATALOGUE.md)) give, for every class and market, these sizes with the result at each and the share of orders above the participation limit at one contract.
