# Optimized versions of the author's open-source ATS strategies

Written 2026-11-29 12:38 Central by `optimized/tools/build_orig.py`.

Every file here is an **optimized version** of one of the open-source strategy classes the author of Automated Trading
Strategies published, and is labeled as such: the class and the file are named `<Class>Optimized`, the class lives in
the namespace `NinjaTrader.NinjaScript.Strategies.AtsOptimized`, and the file's first lines say which settings were
chosen and when. The author's own files are not changed and are not in this folder; they are in the archive
(`downloads/`) and are described in the [catalogue](../CATALOGUE.md#the-authors-open-source-strategies).

**What "optimized" means here.** The alpha is the author's: the form of the entry rule is untouched. An Optimized copy
is the author's code in which the numbers that were fixed in the code became settings. Each copy was accepted only
after (1) a token-by-token comparison showed that, with every new setting at its default, it is the author's class, and
(2) its trade list equalled the author's class at the author's documented settings in NinjaTrader's Strategy Analyzer.
The study then searched the settings (exits, session window, indicator periods, bar period) on NQ and ES, one
contract, 2019 to 2026-11-13, and compared the best candidates with the author's documented set-up (the *reference
set-up*) on runs with one-minute fills and modeled costs, on NQ, ES, MNQ and MES. The objective is the risk-adjusted
return of the daily net result. The method, the score and the cost model are the ones of the replica study:
[how the optimization was done](../optimized/README.md#how-the-optimization-was-done).

**How to read the figures.** They are back-tests, chosen on the same history they show; none is a live result and none
is advice. Where no candidate beat the reference set-up, the delivered class has the author's settings and says so.
A class that holds positions overnight more often than its reference set-up is not delivered as the default (the
holding rule of the study). The catalogue page of each strategy number has the figures of every class on NQ, MNQ, ES
and MES, the settings that changed, the size the cost model supports and the tests of the choice.

**To use one.** Copy the `.cs` file into `Documents\NinjaTrader 8\bin\Custom\Strategies`, with the indicator files its
catalogue entry names under "Needs" where it has any, and compile in the NinjaScript Editor. The defaults are the
settings for NQ and MNQ; the file's header and the table below give the bar period and what to set on ES and MES.
Session times are on the US Central clock.

## Delivered so far: 0 of 204 classes

None yet: the first classes are in the search.

## Choices made in this study without asking

- The unit of work is each of the author's open-source classes. They are worked in descending order of risk-adjusted profitability: the net Sharpe ratio after the strategy's publication in an earlier back-test study of this archive (best documented recipe of the class, at least 30 trades; the whole-window figure where the time since publication is too short). Strategy 57 is first. Classes that trade only on dates written into their code, and classes without a figure, come last.
- The reference set-up is the recipe the class's rank rests on where that is one of the author's published recipe rows; otherwise the author's most recent documented set-up (for a class of the forward-test package, its 2026 deployment). It is applied unchanged to NQ and to ES; tick, point and currency distances on ES are scaled to about one fifth of NQ's in the search, as in the replica study. A recipe documented on another market is carried to NQ and ES at its bar period, and its entry says how distances were converted.
- Where the author's published session can be expressed only through clock times that became settings here, the study uses that session (times converted to US Central) as its reference and searches around it; the comparison with the author's class is made at the class's own defaults.
- The ten best-ranked classes get the largest search budget and the widest range of bar periods.
- A class that sizes its own orders is studied with one base unit; the ratio between the legs of a pair, scale-in ladders and partial exits are not changed.
- Classes that trade a mini against its micro are studied on NQ and ES only (the micro is their second leg).
- Classes that add a data series are compared on Standard fills (NinjaTrader refuses the one-minute fill resolution for them).
- A class whose documented set-up gives fewer than 20 trades on NQ is compared with the author's class on ES instead.
- The search budget is larger for the 30 best-ranked classes than for the others.
- The spec of each class (reference set-up, settings exposed, grids) was drafted and independently reviewed by delegated sessions and then checked by program (token comparison, validator, compile, trade-list comparison).
