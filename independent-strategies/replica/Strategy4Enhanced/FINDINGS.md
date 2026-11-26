# Strategy 4 Enhanced replication findings

> **Native results (2026-11-24).** This is the research record as the research pass wrote it, before the NinjaTrader runs. The class was then compiled and run natively: see *Native verification* in [Strategy4EnhancedIndep.md](../../Strategy4EnhancedIndep.md). Where the text below calls native runs pending, or gives a verdict, it predates those results.

The overall verdict is **partial**. The local 15-minute replay reproduces the complete 1,238-row Analyzer export byte for byte. The 5-minute replay reproduces all 1,048 keyed trades by entry and adds two. The primary Range 36 run has trade-level evidence only because its bars require tick history. NinjaTrader compilation and replay of the delivered source are pending.

## Oracle census

The dumps are headerless. All rows, including trade #0, contributed to the census. Every trade is one NQ contract, with signed price change agreeing with P&L at $20/point. Times are US Central. All three visible panels use the same indicators, direction permissions, brackets and Analyzer properties. Full census and visible settings (`replica/Strategy4Enhanced/analysis/census.txt`, regenerable, not committed)

| Measure | Range 36 | Minute 15 | Minute 5 |
|---|---:|---:|---:|
| Trades | 1,664 | 1,238 | 1,048 |
| Long / short | 871 / 793 | 563 / 675 | 485 / 563 |
| Stop loss / profit target | 932 / 507 | 835 / 365 | 704 / 294 |
| Close position / exit on session close | 223 / 2 | 19 / 19 | 39 / 11 |
| Entries outside 02:00–15:00 by fill stamp | 454 | 567 | 494 |
| Active CME sessions | 67 | 625 | 252 |
| Median holding time | 32.376 s | 0 s | 0 s |
| Entry and exit share a timestamp | 4 | 820 | 625 |
| Exit and next opposite entry share a timestamp | 223 | 19 | 39 |
| Net before costs | −$22,135 | −$30,675 | −$32,140 |

Entries occur during daytime and overnight hours. The Range run has its busiest entry hours at 08:00 and 09:00, with 235 and 225 entries. The minute exit-on-close fills all stamp at 16:00. The two Range session exits stamp just before 16:00. Every same-stamp exit/next-entry pair has a `Close position` exit and changes direction. The mode detector used in the predecessor's replay shared 796 entry times with the 15-minute oracle across 1,006 simulated trades. It used a two-bar crossing proxy, a fixed 02:00–15:00 window, and different risk defaults. [Prior replay:68–86](../../replay/RESULTS.md#L68), [Mode4 source:79–120](../../Strategy45Indep.cs#L79)

## Entry tests

The 2021 post specifies a MACD line crossing its Avg, current ADX above 25, and ADX above its value two bars earlier. The June post introduces the optional session filter. The panel disables it. The open standard NT8 indicator sources supply the local recurrences. The 15- and 5-minute bars are built from all their constituent one-minute rows, end-labeled and anchored at the 17:00 Central session open. Every exported entry and exit stamp is present in the constructed bars. [2021 post:45–67](../../../content/newsletter/2021-01-14-automated-trading-strategy-4/index.md#L45), [June post:84–86](../../../content/strategy-descriptions/2026-06-11-automated-trading-strategies-4-enhanced/index.md#L84), [MACD source:61–100](../../../downloads/gdrive/copy-of-strategy-2-nt8__1pO2V4-fQY31E1UoEHkstJ76LuC7X_JoO/src/Indicators/@MACD.cs#L61), [ADX source:69–119](../../../downloads/gdrive/copy-of-strategy-2-nt8__1pO2V4-fQY31E1UoEHkstJ76LuC7X_JoO/src/Indicators/@ADX.cs#L69)

The conditional entry metric asks whether the first eligible signal at or after the keyed trade's exit predicts the next entry bar and side. For a managed reversal, the eligible signal is on the preceding bar while the old position is still open. No future trade price or next entry label drives a forecast. A separate scan tests raw signal presence and premature opposite signals during a trade. Conditional scores are after the 300-bar warmup. The free-running replay instead uses the 30-bar panel setting from the beginning of each run.

| Fixed reading | Conditional 15m / 1,237 | Conditional 5m / 1,044 | 15m free matching / simulated with X1 | 5m free matching / simulated with X1 |
|---|---:|---:|---:|---:|
| E1. One-bar cross, ADX above two bars earlier, enabled hours and both sides, managed reversal | **1,237** | **1,042** | 1,237 / 1,238 | 1,047 / 1,050 |
| E2. Cross within last two bars | 551 | 518 | 1,166 / 2,002 | 962 / 1,573 |
| E3. Mode4 current/two-bars-ago MACD sign proxy | 501 | 465 | 1,109 / 1,897 | 907 / 1,465 |
| E4. ADX above previous bar | 939 | 802 | 1,028 / 1,149 | 861 / 949 |
| E5. ADX rises on both prior bar-to-bar comparisons | 873 | 748 | 869 / 872 | 743 / 752 |
| E6. ADX threshold only | 595 | 529 | 1,232 / 2,912 | 1,038 / 2,279 |
| E7. Original 02:00–15:00 signal window | 663 | 552 | 664 / 664 | 554 / 554 |
| E8. Flat-only signals | 1,218 | 1,003 | 1,201 / 1,219 | 971 / 1,008 |
| E9. E1 allowing previous MACD/Avg equality | 1,237 | 1,042 | 1,237 / 1,238 | 1,047 / 1,050 |
| E10. Two-bar crossing lookback and one-bar ADX rise | 462 | 431 | 963 / 1,914 | 786 / 1,466 |

E1's raw hits are **1,238/1,238** and **1,045/1,045**, with zero premature opposite signals during a held trade in the tests. E9 ties on both datasets. The implementation uses the native one-bar crossing methods. The next-bar open with two ticks of adverse slippage capped by the fill bar high/low matches **1,238/1,238** and **1,045/1,045** measured entry prices. Without the cap the scores are 1,197 and 1,002. [Entry readings and source basis](analysis/READINGS.md), Entry scores (`replica/Strategy4Enhanced/analysis/entries.txt`, regenerable, not committed), Free-running entry variants and net P&L (`replica/Strategy4Enhanced/analysis/replay.txt`, regenerable, not committed)

## Exit tests

These scores predict a trade's exit from the oracle's entry bar, direction and exact execution price. A match requires the exit bar, signal name and price to the tick. For the reversal cases the model uses indicators to submit its own opposite signal. Post-warmup denominators are 1,238 and 1,045. Free-running scores in the table compare entry and exit stamps, sides, prices, names, quantity and P&L.

| Fixed reading | Conditional exits 15m | Conditional exits 5m | Free matching / simulated, 15m | Free matching / simulated, 5m |
|---|---:|---:|---:|---:|
| X1. Fill-relative stop and limit, strict penetration, nearest bar extreme first, clip stop and reversal slippage, full session-close slippage | 1,237 | 1,044 | 1,237 / 1,238 | 1,047 / 1,050 |
| X2. Signal-close absolute bracket | 183 | 173 | 183 / 1,238 | 173 / 1,050 |
| X3. Always stop first when both reachable | 1,178 | 1,026 | 1,178 / 1,238 | 1,029 / 1,050 |
| X4. Always target first when both reachable | 1,098 | 972 | 1,098 / 1,238 | 974 / 1,050 |
| X5. First extreme chosen by candle direction | 1,183 | 1,016 | 1,183 / 1,238 | 1,019 / 1,050 |
| X6. Full stop slippage | 1,194 | 1,007 | 1,194 / 1,238 | 1,010 / 1,050 |
| X7. Limit fill on touch | 1,229 | 1,038 | 1,229 / 1,238 | 1,041 / 1,050 |
| X8. Clip session-close slippage too | **1,238** | **1,045** | **1,238 / 1,238** | **1,048 / 1,050** |
| X9. Full market slippage on reversal close | 1,235 | 1,038 | 1,235 / 1,238 | 1,041 / 1,050 |
| X10. Marketable bracket takes priority over a pending reversal at the open | 1,237 | 1,044 | 1,237 / 1,238 | 1,047 / 1,050 |
| X11. Skip every protective-exit bar for re-entry | 1,237 | 1,044 | 1,151 / 1,152 | 956 / 957 |
| X12. X8 with a re-entry block after a same-bar reversal and replacement exit | 1,238 | 1,045 | 1,238 / 1,238 | 1,046 / 1,046 |
| X13. X8 with a block on every reversal-fill bar | 1,237 | 1,043 | 1,236 / 1,237 | 1,042 / 1,044 |
| X14. X8 with a re-entry block after a same-bar reversal and replacement stop | 1,238 | 1,045 | 1,238 / 1,238 | 1,046 / 1,046 |

X8 reproduces all 2,286 keyed exits when including warmup-period fills. Nearest extreme first accounts for both possible orders when stop and target are inside a bar. The models with the two possible gap/reversal priorities tied. The source delegates this ordering to NinjaTrader. Market reversals use the same execution price for both legs in these exports. With the panel's entry names and linked managed brackets the native engine produces the exit labels and performance fields. Per-exit-name results and trade differences (`replica/Strategy4Enhanced/analysis/replay.txt`, regenerable, not committed)

## Free-running and complete exports

| Condition | Minute 15 filtered by date | Minute 5 filtered by date |
|---|---:|---:|
| Window | 01/01/2023–11/13/2026 | 11/01/2025–11/13/2026 |
| Oracle / simulated trades | 1,238 / 1,238 | 1,048 / 1,050 |
| Shared entry stamp and side | 1,238 | 1,048 |
| Entry recall / precision | 100% / 100% | 100% / 99.81% |
| Full trading and performance fields matched by entry | 1,238 / 1,238 | 1,048 / 1,048 |
| Exact CSV rows at their original ordinal | 1,238 / 1,238 | 547 / 1,048 |
| Net simulated / keyed | −$30,675 / −$30,675 | −$31,340 / −$32,140 |

The excursion model includes entry and exit fills and the highs/lows of all bars during the trade. It includes the terminal bar's high and low only when the trade exits on session close. This affects reporting only. The NinjaScript uses Analyzer-native excursion tracking.

| Excursion reading | 15m matched rows | 5m matched rows by entry, excluding ordinal |
|---|---:|---:|
| M1. Exclude terminal high/low for all exit types | 1,221 | 1,041 |
| M2. Include terminal high/low for all exit types | 43 | 49 |
| M3. Include terminal high/low only for session-close exits | **1,238** | **1,048** |
| M4. Include terminal high/low if exit is after the entry bar | 853 | 663 |

The **15-minute Python reconstruction** and the keyed CSV both have SHA-256 `9e8a5bb266585515e6080ed0e793f56ba507252da6a85f5a6ffffdeb6dd0115b`. The 5-minute export gains two rows, shifting subsequent ordinals. Full field and hash check (`replica/Strategy4Enhanced/analysis/full_check.txt`, regenerable, not committed)

## What remains unresolved

The 5-minute simulated-only trades are a short at **2026-05-21 00:35** and a long at **2026-10-18 22:30**, both $400 targets on the entry bar. Each follows a reversal and stop loss of the replacement on the same bar. Two other examples of that sequence, **2025-11-03 22:20** and **2026-01-05 23:20**, do produce immediate re-entries in the keyed export. X12 and X14 trade the two false positives for two false negatives. X13 also filters valid rapid reversals. The local bars yield a qualifying MACD cross and ADX reading in all four cases. The order-state cause remains unresolved, and the delivered C# lets NT8 handle these cases through ordinary managed orders. Four cases with their indicator values (`replica/Strategy4Enhanced/analysis/full_check.txt`, regenerable, not committed)

The primary **Range 36** bar sequence and each trade's intra-bar price path remain unverified locally. Subsecond Range timestamps and OHLC from one-minute data cannot establish those bars. The exported timing, bracket deltas, directions, quantity, and reversal labels are consistent with the implemented rule. The Range run and the other two native replay configurations are in [RESULT.json](../../../../ats-strategies-backtests/2026-11-24-replication/Strategy4Enhanced/RESULT.json).

The enabled semantics of the optional session/week filters, trailing stop, daily limits, and drawdown limit remain unverified. Their inputs match the panel and their independent behavior is documented in [Strategy4EnhancedIndep.md](../../Strategy4EnhancedIndep.md).

## Reproducing the local analysis

Run from this directory with Python 3. The scripts use the 1-minute and oracle files in place. All test readings are logged in [analysis/READINGS.md](analysis/READINGS.md).

```sh
python3 -B analysis/census.py > analysis/census.txt
python3 -B analysis/entries.py > analysis/entries.txt
python3 -B analysis/replay.py > analysis/replay.txt
python3 -B analysis/full_check.py > analysis/full_check.txt
python3 -B analysis/verify.py > analysis/verify.txt
```
