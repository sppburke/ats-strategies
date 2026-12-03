## Carrying capacity

You asked for versions that can trade as many contracts as possible without hurting returns, with $50 million of assets as the eventual aim. This section says what the cost model gives for the delivered versions at larger sizes, and what stands in the way. Everything here is model output on back-test trade lists. Larger sizes in these tables were modeled. The model has not been calibrated to real fills.

**How size is costed.** The cost model prices each run's trade list again with N contracts per entry:

- For a market or stop order, which is sent at once, the model takes the greater of two impact estimates on top of spread and fees. One uses the instrument's minute volatility and expected minute volume. The other uses the mini's daily volatility and the daily volume of the mini and its micro together, in mini equivalents. For an order of N contracts in the main scenario, the model multiplies that estimate by (√N − 1) to get the impact per contract. A single order of one contract therefore pays no impact; orders of one version on one side in one minute count as one larger order.
- A target is a resting limit order. It is filled only up to a share of the volume that traded at or through its price in that minute; the rest leaves at market at the following minutes' opens and pays for it.
- Each minute has a participation limit: the largest order the model accepts in that minute without counting a breach. It is the smaller of two amounts. One is a share of the volume the model expects in the instrument's own book (for an order sent at once: 0.75% for NQ, 1% for ES, 0.5% for MNQ and 0.75% for MES in the base parameters). The other is the mini's share of the volume of the mini and its micro together, in which the micro's volume counts at half, ten micros to one mini (in the conservative parameters it does not count at all). The model flags a market or stop order above this forecast limit; it does not refuse the fill. For the unfilled part of a target, it uses the smaller of forecast and realized volume in each book. It flags the exit if the whole remainder exceeds the limit at the first open or if any order used to liquidate it exceeds its own minute's limit.

**How the sizes were searched, and how to read the table.** N goes up from 1 one contract at a time. The search ends at 150 contracts, or earlier once eight sizes in a row have brought no new best profit and the three other searches below have each met their first failing size.

- "Most net $/day among the sizes searched" is the best daily result among holding no position and the consecutive sizes reached before the search stopped. "At N contracts" gives the winning size. A size priced separately for the cost table counts only if the consecutive search reaches it. A winning size of 150 reaches the search ceiling, and the search does not show that every larger size earns less.
- "N keeping 90%" and "N keeping 2/3" are the last size of the unbroken run of sizes, from 1 upward, at which the Sharpe ratio is still that share of the one-contract Sharpe ratio.
- "N within the participation limit" is the last size of the unbroken run from 1 upward at which the model could close every position and both participation tests pass. No more than 10% of entries may be flagged. Separately, no more than 10% of exits needing market execution may be flagged. These include market and stop exits and unfilled target remainders. Each trade counts at most once in the exit test. Zero means the test already fails at one contract. It does not mean that one contract cannot be traded.
- "Capital carried" is the daily standard deviation of net profit at that size divided by 0.5%: the account size for which that position has a volatility of 0.5% a day (about 8% a year). The 0.5% is my assumption; halve it and every capital figure doubles, with half the return on capital. It describes the volatility of a back-test, not what can be executed.
- "Break-even extra slippage" is how many more ticks per side one contract could lose before its net profit is zero. Where it is negative, it is the cost per side the version would have to save to break even.
- The second row of each pair ("half impact") halves the model's size-dependent impact, as a sensitivity.

A class sends the size its own code gives it ("Installing and running", "Size"); these tables multiply a trade list, they do not show that a class can be set to that size without a change to its source.

<<capacity_table>>

**The delivered versions as one book.** One contract of each, same instrument, daily profits added up (days on which a strategy has no trade count as zero). The table appears once two or more strategies are in this folder:

<<book>>

**The book at size, under four sizing rules.** Each row sizes every delivered version by one rule, prices each version on its own and adds up the daily results. When two strategies send orders in the same minute, separate pricing can count the same volume for both. No rule goes above a version's most profitable size among those searched, and a version with no profitable size is left out.

- The first rule takes the smaller of each version's participation-limit size and its most profitable size in the search. A version gets no position when either size is zero.
- For the second rule I raised a zero participation-limit size to one contract before taking the smaller size. The same profit cap applies. That floor is my choice (one contract can be traded; the limit is about adding to it). It is not a size that passes the limit test.
- *Sizes keeping two thirds of the one-contract Sharpe ratio* and *sizes with the most net profit among those searched* ignore the participation limit. Many of their orders are above it, where the impact formula has no support.

First NQ and ES alone on their whole history, which are the figures the summary quotes:

<<sized_book>>

With MNQ and MES added, the next table and the minis-only comparison below it use the session dates shared by all four instruments. MES starts on 2021-12-01. Seven ES session dates are missing from the available MES dates, April 6 and 7 and April 10 through 14, 2023. Both matched tables omit those dates, so adding micros changes both the instruments and the period relative to the first table.

<<sized_book_all>>

NQ and ES alone on the session days of that second table, so that the two can be compared like for like:

<<sized_book_same_days>>

**With the NinjaBot versions added.** The six delivered NinjaBot versions (`/mnt/data/ninja-bot/Optimized Strategies/README.md`) and the delivered versions of this folder as one book, sized by the same four rules and with the same caveats. NQ and ES alone:

<<combined_book>>

With MNQ and MES added (the session dates shared by all four instruments, as above):

<<combined_book_all>>

NQ and ES alone on the session days of that table:

<<combined_book_same_days>>

<<alt_books>>

**What this says about $50 million.**

- $50 million at 0.5% daily volatility is a book whose daily profit has a standard deviation of $250,000. The tables above give the standard deviation of the delivered versions' back-tests under each sizing rule. For this folder's strategies alone: <<target_reach>> With the NinjaBot versions added: <<combined_target_reach>> Those figures are neither a ceiling on what could be carried nor sizes shown to be executable. <<over_target>>
- Two things stop size in the model, the participation limit and the profit per trade, and which comes first differs by version. <<binding>>
- The participation limit. Where the limit size is zero or one and the most profitable size is in the tens, the impact formula is being stretched over orders that are a large share of a thin minute, where it has no support. Read those rows as "the profit per trade is large enough to pay for a lot of modeled impact", not as "this size can be traded". The table below shows where each version's entries fall and how much traded in the minute of the entry.

<<liquidity>>

- Where the volume is. The table gives the median volume of single one-minute bars since 2024 at clock times where these strategies' orders fall. In these back-tests an order sent at the close of a bar is filled in the next minute, so a decision on a bar that ends at 09:00 is filled in the minute ending 09:01. NinjaTrader's exit at the session close is filled in the minute ending 16:00.

<<minute_volume>>

  NinjaTrader's own setting for the time of the session-close exit has no effect in a back-test. Its help guide says of the exit: "On historical data, IsExitOnSessionCloseStrategy will cause positions to be exited at the close of the last bar of the session." Of `ExitOnSessionCloseSeconds`, the number of seconds before the session's end at which the exit triggers, it says: "This is a real-time only property, it will not have any effect on your ExitOnSessionClose time in backtesting processing historical data." (NinjaTrader 8 help guide, pages "IsExitOnSessionCloseStrategy" and "ExitOnSessionCloseSeconds", read on 2026-11-29.) <<session_close>> Raising it in real time is therefore a change no back-test in this folder measures, and I did not add a setting that closes positions at a clock time to any class. Where a class has a trading window of its own, as 115 has, the end of the window does this job and is tested.
- The profit per trade. The table below gives, per contract and round trip, what an average trade of each delivered version earns before costs and what the model charges at five sizes. Where the cost passes the gross profit, the average trade loses money. <<nprofit_range>>

<<edge_table>>

- Working an order over several minutes was tested in a separate study, and no schedule qualified. Two of its four NQ trade lists are from this folder's classes **at their reference set-ups, not at the delivered settings**: 115 on 73-minute bars and 134 on 34-minute bars (runs `par2_Strategy115Optimized_NQ` and `par2_Strategy134Optimized_NQ`, Standard fills), each replayed on the last quarter of its history (2024-11-26 to 2026-11-13) with every order worked over 1 to 30 minutes. With the conservative parameters no size of either passed the study's deployment test, and with the base parameters there was no size of either at which every mandatory exit finished on time. For 115 the best modeled result of every size was negative on those dates in both parameter sets (base parameters, five contracts: between −$265 and −$442 a day over the eight schedules). For 134 a longer schedule and a larger size raised the modeled profit in the base parameters: $40 a day at one contract, $100 a day at five contracts worked over one minute and $195 over 30 minutes, $710 a day at 50 contracts worked over 15 minutes; with the conservative parameters the best figure at any size was $60 a day. None of those sizes passed the on-time test: at five contracts 63% of the exits that had to be executed finished late when worked over one minute, 44% over five minutes and 19% over 30. The classes have no order-slicing setting. Study: `evidence/capacity/WORKED_ORDERS_REPORT.md`.
- I repeated that replay at this folder's settings for every delivered version and every labeled alternative: their one-minute-fill trade lists on NQ and on ES, over the whole history, with the cost model's main parameters (the study reported its base and conservative parameters on the last quarter of the history). The replay releases an order a minute at a time and never more than the model's limits allow: 0.75% of a minute's volume on NQ and 1% on ES for an order sent at once, 3% and 5% for one worked through the minute. An entry is worked over T minutes, and what has not filled by then is canceled, so the position can be smaller than intended. An exit is worked over T minutes. If it has not finished by then, or by the end of the session, it continues until the position is flat and counts as late. An exit at a set clock time starts T−1 minutes before that time. A worked fill is priced at the average of the minute's open, high, low and close. The table is for orders worked over three minutes. Each size cell gives the net profit a day, the Sharpe ratio in brackets, and the share of the executed exits that finished late.

<<worked_table>>

  <<worked_tail>> The study's own test is stricter than anything used here: it fails a size as soon as one exit is late or one trade cannot be priced.

  The last four columns apply rules that are mine, not the study's. A size counts while it is priced and no more than a tenth of its executed exits finish late, which is the tolerance of the participation test above. Sizes are taken from the ladder 1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 25, 30, 40, 50, 75 and 100 contracts, from one contract up to the first that fails ("Last size with exits on time", with what stops it). Among those sizes the table gives the one with the most net profit a day, and the last ones, not above it, at which the Sharpe ratio is still 90% and two thirds of the position's one-contract Sharpe ratio in the same replay. Each of those cells gives the size, then the net profit a day and the Sharpe ratio at it.

  The six delivered NinjaBot versions in the same replay, from their one-minute-fill trade lists on NQ and ES (`/mnt/data/ninja-bot/Optimized Strategies/README.md` describes those versions):

<<worked_table_nb>>

- The same positions as one book. Each position trades at its size under one of the three rules, the positions' daily results are added up day by day, and capital is the book's daily standard deviation divided by 0.5%, as in the tables above. The rows for one minute use the same rules on the replays with orders worked over one minute. The last rows add the six NinjaBot versions, each at its own size under the same rule.

<<worked_book>>

  Four things to hold against these figures. The sizes were chosen where each position's replay was best, on the same history the figures come from. A late exit is priced by the replay, but it is a position still open after its deadline, and where the deadline is the end of the session it is a position carried through the break. <<worked_note>> And the replay was not fitted to a real fill, while every class of this folder sends its whole order at once: the classes have no setting that works an order this way. A separate [order worker](../order-worker/README.md) worked orders on simulated accounts in two Market Replay runs on 2026-12-01. The ledgers behind both tables are in `evidence/capacity/worked/` (every size of the ladder, day by day, at one and at three minutes); `evidence/capacity/worked_115/` holds the other schedule lengths for 115.
- Whether settings chosen for size would be different ones was not examined for these strategies (for the NinjaBot strategies the selection was repeated at 10 and 25 contracts).
- The tables do not measure whether adding instruments or strategies would raise or lower executable capacity. The ES and MES rows give each strategy's size when priced on its own. Strategies that trade in different minutes can raise the book's volatility, depending on how their daily net profits move together. Orders in the same minute can compete for the same volume or offset each other. For strategies with a larger profit per trade and slower signals, the same impact is a smaller share of the trade.

**How far to trust it.** The model is built from public market-structure sources and the one-minute bars. It has not been fitted to a single real fill of yours, and its results move with its impact coefficient. <<half_impact>> The way to find the real figure is to trade one contract, then two, then five, and compare the fills with the model's prices. To price a trade list, `tools/lib/capacity.py` requires a valid Analyzer run ID and reads its `meta.json`, even when you supply the trades separately. Known gaps: the bars near the quarterly contract rolls are thin, which lowers the calculated limits on those days (the continuous history holding the expiring contract is a possible explanation that I did not verify, and the capacity of another expiry was not measured); orders of different strategies in the same minute are priced as if each were alone; overnight liquidity is taken from the bars' volume without any depth data.
