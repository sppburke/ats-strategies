# Optimized versions of the author's open-source ATS strategies

Written 2026-11-29 21:55 Central by the study's generator (`build_orig.py`).

Every file here is an **optimized version** of one of the open-source strategy classes the author of Automated Trading
Strategies published, and is labeled as such: the class and the file are named `<Class>Optimized`, the class lives in
the namespace `NinjaTrader.NinjaScript.Strategies.AtsOptimized`, and the file's first lines say which settings were
chosen and when. The author's own files are not changed and are not in this folder; they are in the archive
(`downloads/`) and are described in the [catalogue](../CATALOGUE.md#the-authors-open-source-strategies).

**What "optimized" means here.** The alpha is the author's: the form of the entry rule is untouched. An Optimized copy
is the author's code in which the numbers that were fixed in the code became settings. Each copy was accepted only
after (1) a token-by-token comparison showed that, with every new setting at its default, it is the author's class, and
(2) its trade list equalled the author's class in NinjaTrader's Strategy Analyzer at the author's documented settings (where the
author's session cannot be set on a Central clock, at the class's own defaults; the class's page says so). The author's Strategy
Builder block, a comment at the end of some files, is not carried over: a copy cannot be opened in the Strategy Builder.
The study then searched the settings (exits, session window, indicator periods, bar period) on NQ and ES, one
contract, 2019 to 2026-11-13, and compared the best candidates with the author's documented set-up (the *reference
set-up*) on runs with one-minute fills and modeled costs, on NQ and ES (from 2019-01-02), MNQ (from 2019-05-06) and MES (from
2021-12-01, where their data start here). A recipe the author documents for one market or bar period is used as the reference on all four. The objective is the risk-adjusted
return of the daily net result. The method, the score and the cost model are the ones of the replica study:
[how the optimization was done](../optimized/README.md#how-the-optimization-was-done).

**Classes the author wrote to act on every tick** (`Calculate.OnEachTick` or `OnPriceChange`) are delivered in two
variants, each labeled. `<Class>Optimized` is the *bar-close variant*: the same rules evaluated once per bar close,
which is how every back-test on bars runs, so its figures cover 2019 to 2026-11-13. `<Class>OptimizedEachTick` is the
*each-tick variant*: the author's mode, studied on the tick history, which starts in late November 2025; its evidence is
that one year only (none is delivered yet). A back-test on bars says nothing about how an each-tick class behaves in real time.

**How to read the figures.** They are back-tests, chosen on the same history they show; none is a live result and none
is advice. Where no candidate beat the reference set-up, the delivered class has the author's settings and says so.
A candidate is not delivered as the default when more than 5% of its trades are held longer than ten hours on NQ or on ES
and fewer than 1% of the reference set-up's trades on that market are (the holding rule of the study). The catalogue page of each strategy number has the figures of every class on NQ, MNQ, ES
and MES, the settings that changed, the size the cost model supports and the tests of the choice.

**To use one.** Copy the `.cs` file into `Documents\NinjaTrader 8\bin\Custom\Strategies`, with the indicator files its
catalogue entry names under "Needs" where it has any, and compile in the NinjaScript Editor. The defaults are the
settings for NQ and MNQ; the file's header and the table below give the bar period and what to set on ES and MES.
Session times are on the US Central clock. To reproduce the runs behind the figures: Strategy Analyzer, the front contract with
merged back-adjusted data, order fill resolution High (1 minute), slippage 0, no commission, default trading hours; the study's
costs are charged afterwards.

## Delivered so far: 11 of 204 classes

How much capital the delivered versions could carry together, by the cost model: [BOOK.md](BOOK.md).

Net result a day at one contract after modeled costs (whole history) and the Sharpe ratio, reference set-up → delivered settings.

| Strategy | Class file | Result | Score (reference) | NQ a day (Sharpe) | ES a day (Sharpe) | Bars NQ / ES | On ES and MES set | Page |
|---|---|---|---:|---|---|---|---|---|
| 57 | [`Strategy57Optimized.cs`](Strategy57Optimized.cs) | optimized (`s2`); bar-close variant | 1.02 (0.57) | $51 → $55 (0.85 → 0.98) | $8 → $11 (0.31 → 0.42) | 31 / 31 min | the same | [page](../catalogue/strategy-57.md#strategy57) |
| 102 | [`CHAuthorityVWAP_Simple_FixedOptimized.cs`](CHAuthorityVWAP_Simple_FixedOptimized.cs) | optimized (NQ `s2a`, ES `s1`) | 0.94 (0.10) | $8 → $61 (0.18 → 0.98) | −$9 → $18 (−0.35 → 0.56) | 7 / 5 min | the same | [page](../catalogue/strategy-102.md#chauthorityvwap_simple_fixed) |
| 32 | [`Strategy32Optimized.cs`](Strategy32Optimized.cs) | optimized (NQ `s1b`, ES the author's) | 0.69 (0.60) | $79 → $68 (0.82 → 0.84) | $10 → $10 (0.19 → 0.19) | 35 / 59 min | `EntryStartHour=0`, `EntryEndHour=10`, `CrossLookbackBars=1`, `LinRegres=14`, `VMARes=14`; on ES `s1` is better ($12 a day, Sharpe 0.37) | [page](../catalogue/strategy-32.md#strategy32) |
| 3 | [`Strategy3Optimized.cs`](Strategy3Optimized.cs) | optimized (NQ `s1`, ES `s1b`) | 0.72 (-0.44) | −$14 → $285 (−0.05 → 1.06) | −$83 → $46 (−0.52 → 0.31) | 60 / 88 min | `PfePeriod=14` | [page](../catalogue/strategy-3.md#strategy3) |
| 66 | [`Strategy66aOptimized.cs`](Strategy66aOptimized.cs) | optimized (`s2`) | 1.07 (0.53) | $14 → $92 (0.47 → 0.92) | $6 → $51 (0.30 → 0.86) | 40 / 40 min | the same | [page](../catalogue/strategy-66.md#strategy66a) |
| 1 | [`Strategy1Optimized.cs`](Strategy1Optimized.cs) | optimized (NQ `s1`, ES `s1b`) | 0.40 (-0.54) | $30 → $168 (0.13 → 0.93) | −$75 → −$13 (−0.57 → −0.12) | 102 / 102 min | `LinRegres=10`, `VMARes=14` | [page](../catalogue/strategy-1.md#strategy1) |
| 81 | [`AutoStrategy93Optimized.cs`](AutoStrategy93Optimized.cs) | optimized (NQ `s1`, ES `s2`) | 1.12 (0.15) | $33 → $126 (0.64 → 1.10) | $12 → $72 (0.56 → 1.16) | 18 / 18 min | `ProfitTargetFraction=0.01075`, `FoscPeriod=25` | [page](../catalogue/strategy-81.md#autostrategy93) |
| 81 | [`AutoStrategy98Optimized.cs`](AutoStrategy98Optimized.cs) | optimized (`s1b`) | 1.08 (-0.22) | −$12 → $63 (−0.34 → 0.94) | −$6 → $23 (−0.26 → 0.67) | 22 / 22 min | the same | [page](../catalogue/strategy-81.md#autostrategy98) |
| 28 | [`Strategy28Optimized.cs`](Strategy28Optimized.cs) | optimized (NQ `s2`, ES the author's) | 0.41 (0.39) | $154 → $94 (0.95 → 0.57) | −$17 → −$17 (−0.22 → −0.22) | 30 / 45 min | `EntryFastPeriod=36`, `ExitFastPeriod=36`, `ExitSlowPeriod=72`, `ExitCrossLookback=1`; on ES `s1b` is better ($53 a day, Sharpe 0.69) | [page](../catalogue/strategy-28.md#strategy28) |
| 75 | [`AutoStrategy77Optimized.cs`](AutoStrategy77Optimized.cs) | optimized (`s1`) | 1.37 (0.69) | $89 → $128 (0.80 → 1.09) | $4 → $79 (0.35 → 1.26) | 18 / 18 min | `StdDevThreshold=13.2` | [page](../catalogue/strategy-75.md#autostrategy77) |
| 13 | [`Strategy13Optimized.cs`](Strategy13Optimized.cs) | optimized (NQ the author's, ES `s2`) | 0.80 (0.56) | $178 → $178 (0.78 → 0.78) | $16 → $49 (0.13 → 0.37) | 48 / 53 min | `Period=22`, `FastPeriod=13`, `SlowPeriod=22` | [page](../catalogue/strategy-13.md#strategy13) |

## Choices made in this study without asking

- The unit of work is each of the author's open-source classes. They are worked in descending order of risk-adjusted profitability: the net Sharpe ratio after the strategy's publication in an earlier back-test study of this archive (best documented recipe of the class, at least 30 trades; the whole-window figure where the time since publication is too short). Strategy 57 is first. Classes that trade only on dates written into their code, and classes without a figure, come last.
- The reference set-up is the recipe the class's rank rests on where that is one of the author's published recipe rows; otherwise the author's most recent documented set-up (for a class of the forward-test package, its 2026 deployment). It is applied unchanged to NQ and to ES; tick, point and currency distances on ES are scaled to about one fifth of NQ's in the search, as in the replica study. A recipe documented on another market is carried to NQ and ES at its bar period, and its entry says how distances were converted.
- Where the author's published session can be expressed only through clock times that became settings here, the study uses that session (times converted to US Central) as its reference and searches around it; the comparison with the author's class is made at the class's own defaults.
- The ten best-ranked classes get the largest search budget and the widest range of bar periods. Strategy 57, the best-ranked class, got a wider first search set by hand: fifteen bar periods (its entries depend on the bar period more than on any setting) and stop and target distances that a position can reach before the session close, next to the author's 10000-tick values.
- Every run fills on one-minute data or on the bars themselves. Where the author's published tests used one-tick fills, the class's page says so; the data source has tick history from late November 2025 only, and a tick-fill run makes no trades before that.
- The sixty best-ranked classes get a second grid after their first: settings whose first choice sits on the edge of the first grid get values beyond it, settings chosen inside their list are refined around the choice, bar periods likewise; the first grid's sets count as earlier trials. Strategies 57 and 3 got theirs by hand, with a written design before any run. The decision is made on all candidates together.
- Every search, final and reference run has NinjaTrader's own slippage setting at 0; costs are charged afterwards by the study's cost model. A class's own slippage default (1 or 2 ticks in some of the author's classes) is left as it is in the class file but is not used in the study.
- Two variants for each-tick classes was decided by the owner of this archive (2026-11-29). Chosen here without asking: the bar-close variant keeps the name `<Class>Optimized` and differs from the study copy in one line (`Calculate.OnBarClose`); the each-tick variant is named `<Class>OptimizedEachTick`, is searched on the exported tick history (bid, ask and last of every trade) with a simulator whose port of the class is checked against NinjaTrader's own trades, gets a setting for the number of entries a bar may have, and is checked in NinjaTrader's Playback.
- The joint choice of a class is the candidate with the highest score over NQ and ES together. Since 2026-11-29 22:00 an index (NQ with MNQ, ES with MES) gets its own candidate, the author's reference settings included, when that one scores at least 0.10 more there than the joint choice, on the mean of the mini and the micro, and keeps the author's settings when the joint choice does not beat them there (before, the joint choice was delivered on every market). The score in the table is the mean over the four markets of what is delivered and, in parentheses, of the reference set-up (a range-normalized Sharpe ratio of daily results after modeled costs, the mean of the whole history's and of 2024 to 2026's). Where another tested candidate is still better on ES (net result and both Sharpe ratios), the table above says so, and the class's page lists every candidate on every market with its settings.
- A class that sizes its own orders is studied with one base unit; the ratio between the legs of a pair, scale-in ladders and partial exits are not changed.
- Classes that trade a mini against its micro are studied on NQ and ES only (the micro is their second leg).
- Classes that add a data series are compared on Standard fills (NinjaTrader refuses the one-minute fill resolution for them).
- A class whose documented set-up gives fewer than 20 trades on NQ is compared with the author's class on ES instead.
- The search budget is larger for the 30 best-ranked classes than for the others.
- The spec of each class (reference set-up, settings exposed, grids) was drafted and independently reviewed by delegated sessions and then checked by program (token comparison, validator, compile, trade-list comparison).
