# Strategy 2 Enhanced replication findings

> **Native results (2026-11-24).** This is the research record as the research pass wrote it, before the NinjaTrader runs. The class was then compiled and run natively: see *Native verification* in [Strategy2EnhancedIndep.md](../../Strategy2EnhancedIndep.md). Where the text below calls native runs pending, or gives a verdict, it predates those results.

The local simulation reproduced every scored trade of the all-filters-off baseline, including every export field. The primary oracle matched for all 1,055 trades after warm-up, and the separate shorter oracle matched for all 289 trades from its actual run start. The delivery is marked **blocked** under the task's evidence rules. An initial preview of the reference replay documentation exposed an unrelated license fingerprint. It played no part in the model, data processing, or source, but the task's hard rule voids the handoff.

> **Orchestrator's note (2026-11-24).** The *void* or *blocked* status above is procedural, not a finding about the strategy. While reading an earlier revision of [replay/RESULTS.md](../../replay/RESULTS.md), the agent saw a 12-character prefix of the SHA-256 hash of the reader's license key, which that file then printed. The prefix is not the key and was not used. The class contains no license logic, and the line has since been removed from the document and from the repository's history. The class was then compiled and run in NinjaTrader against the keyed build's own exports; the outcome is in the *Native verification* table of [Strategy2EnhancedIndep.md](../../Strategy2EnhancedIndep.md).

## Oracle and data

| Measure | Primary | Secondary |
|---|---:|---:|
| Analyzer date range | 2019-01-01 to 2026-11-13 | 2025-11-01 to 2026-11-13 |
| Headerless trades, starting at row 0 | 2,159 | 289 |
| Long / short | 1,104 / 1,055 | 151 / 138 |
| `LongEntry` / `ShortEntry` | 1,104 / 1,055 | 151 / 138 |
| Native `Close position` / `Exit on session close` | 741 / 1,418 | 102 / 187 |
| Close-position exits shared with a new opposing entry at the same time and price | 741 / 741 | 102 / 102 |
| Trades opened and closed on the same bar | 56 | 5 |
| Hold in minutes, min / median / max | 0 / 444 / 1,308 | 0 / 432 / 1,308 |
| CME sessions with 1 / 2 / 3 / 4 / 5 / 6 trades | 867 / 381 / 153 / 15 / 1 / 1 | 109 / 57 / 19 / 1 / 1 / 0 |
| Maximum entries per calendar date | 5 | 4 |
| Trades crossing session boundaries | 0 | 0 |
| Contracts per trade / USD per point | 1 / $20 | 1 / $20 |
| Net pre-commission P&L over full export | −$33,645 | −$33,905 |

Entries occur on Sundays through Fridays across both overnight and daytime hours. The full hour, weekday, calendar-date and session breakdowns are in the oracle profile (`replica/Strategy2Enhanced/analysis/profile_oracles.txt`, regenerable, not committed).

The Oracle's regular entry and reversal labels align to 36-minute end stamps measured from 17:00 Central. The session's last bar is clipped to its end, normally 16:00. With early closes the same grid ends at the shorter session boundary. Of the full primary entries, 2,103 land on the regular grid and 56 on truncated bars. Over the local data span, all 1,063 primary and all 289 secondary trades have entry and exit stamps on reconstructed bars. All entry prices equal the reconstructed bar's open. All 459 aggregate reversal fills equal the reversal bar's open and all 893 aggregate session exits equal the session's last close. The CSV's final source minute is labelled 15:59. The builder preserves the scheduled 16:00 label for that bar. Neither oracle has a trade that uses that final close. Alignment output (`replica/Strategy2Enhanced/analysis/replay.txt`, regenerable, not committed)

The shorter oracle and the primary overlap on 287 entry time/side pairs, all identical apart from row number. The other two shorter-run entries occur on November 3, 2025, the first trading day for that run. Restarting the indicator recurrences at November 2, 17:36 Central reproduces both. The full-history initialization predicts the primary oracle's two different entries on that date.

## Rule and alternatives

The January 2026 post describes continuity with original Strategy 2, then uses wording that can mean two crossings on the same bar. The original post and both open source editions specify the MACD level plus the one-bar ADX/ADXR cross. The original post also mentions 14 periods in its ADXR prose, while the open indicator's `Interval` determines the lag and `Period` determines the ADX length. These discrepancies define the three gate readings and two lag readings below. The file listing for the extracted W4 ForwardTest v4 package supplied no Strategy 2 source. [Enhanced post:47–51](../../../content/newsletter/2026-01-08-automated-trading-strategy-2-updated/index.md#L47) [Original post:54–79](../../../content/strategy-descriptions/2021-01-14-automated-trading-strategy-2/index.md#L54) [Open Strategy2.cs:64–90](../../../downloads/gdrive/copy-of-strategy-2-nt8__1pO2V4-fQY31E1UoEHkstJ76LuC7X_JoO/src/Strategies/Strategy2.cs#L64) [Open Strategy2v2.cs:79–83](../../../downloads/gdrive/strategy2v2__1trAj5zHtvAHJfXa95MrY4EJEB7oGStbq/src/Strategies/Strategy2v2.cs#L79) [Open @ADXR.cs:47–60](../../../downloads/gdrive/copy-of-strategy-2-nt8__1pO2V4-fQY31E1UoEHkstJ76LuC7X_JoO/src/Indicators/@ADXR.cs#L47)

- The exact local reading uses the open MACD(12,26,9), ADX(14), and ADXR(10,14). A long requires MACD at or above its signal line and ADX crossing above ADXR. A short uses the symmetric conditions. Repeated signals for the held side leave the position unchanged.
- A new signal while flat or an opposite signal while holding a position generates a managed entry. The opposite entry reverses the existing position at the next bar's open and gives the old trade the native `Close position` label. A native session exit is the only other exit in these runs.
- An order submitted on the penultimate bar can fill on the final bar or reverse a held position there. Any resulting position then closes at the final close. A signal on the last bar does not submit an entry for the next session.

For each signal/lag combination, the strict previous-side comparison and the comparison allowing prior equality were scored independently. Their scores are identical in all three contexts below. The C# uses native `CrossAbove` and `CrossBelow` with lookback 1, following the original source. The oracle does not resolve prior equality beyond the measured bars.

### Scores for every reading

Each score lists conditional next entry, conditional exit including price, and fully identical free-running trades, in that order. Conditional entry starts from the previous oracle exit, including the causal signal bar for a same-stamp reversal. Conditional exit starts with the observed entry and position, so earlier simulation errors cannot affect the result. Free-running identity uses all export fields other than the original primary row ordinal. Precision and recall are based on shared entry time and side.

| Signal / ADXR lag / session behavior | Primary after 300 bars | Secondary, fresh initialization | Secondary, continuous initialization |
|---|---:|---:|---:|
| ADX cross + MACD level / 10 / pending fills first; last signals blocked | **1,054/1,054 · 1,055/1,055 · 1,055/1,055** | **288/288 · 289/289 · 289/289** | 287/288 · 288/289 · 287/289 |
| ADX cross + MACD level / 14 / same session behavior | 102/1,054 · 716/1,055 · 74/1,055 | 29/288 · 193/289 · 19/289 | 29/288 · 193/289 · 19/289 |
| Both cross / 10 / same session behavior | 80/1,054 · 750/1,055 · 56/1,055 | 24/288 · 206/289 · 16/289 | 23/288 · 205/289 · 15/289 |
| Both cross / 14 / same session behavior | 10/1,054 · 695/1,055 · 5/1,055 | 4/288 · 184/289 · 1/289 | 4/288 · 184/289 · 1/289 |
| MACD cross + ADX level / 10 / same session behavior | 61/1,054 · 638/1,055 · 42/1,055 | 21/288 · 176/289 · 14/289 | 20/288 · 175/289 · 13/289 |
| MACD cross + ADX level / 14 / same session behavior | 29/1,054 · 601/1,055 · 16/1,055 | 12/288 · 166/289 · 6/289 | 11/288 · 166/289 · 6/289 |
| ADX cross + MACD level / 10 / strict; suppress final-bar pending fills | 1,054/1,054 · 1,037/1,055 · 1,011/1,055 | 288/288 · 285/289 · 280/289 | 287/288 · 284/289 · 278/289 |
| ADX cross + MACD level / 10 / strict; allow final-bar signals into next session | 1,033/1,054 · 1,055/1,055 · 1,050/1,055 | 285/288 · 289/289 · 289/289 | 284/288 · 288/289 · 287/289 |

The last row generates three extra secondary trades even though it matches 289/289 oracle records. Its secondary precision falls to 98.97%. The exact reading achieves 100% recall and precision in both main comparisons, at +$57,580 primary and −$33,905 secondary. Raw scores include entries shared, recall, precision, P&L, and MAE/MFE matches for all 42 runs. Full replay output (`replica/Strategy2Enhanced/analysis/replay.txt`, regenerable, not committed)

## Exactness and remaining work

The replay reads the local one-minute file in place and builds all orders without reference to the oracle. A separate verifier serializes the simulation and then compares bytes. The primary compares rows 1104–2158, renumbered from 0 on both sides. Its score window starts on 2022-12-21 09:48 Central. The secondary starts on 2025-11-02 17:36 Central and compares all 289 original rows, with original row numbering. Both date windows end on 2026-11-13.

| Local export | Verified SHA-256 | Matched |
|---|---|---:|
| Primary slice | `a629e081db2b502ab5737e2c4f0014b1fe2cc06549d12ee433368045f571fd81` | 1,055 / 1,055 |
| Entire secondary | `d0ebfb6d6396f3755851f5b8089bf15ddf50892f20fb043217abc26fd09d276c` | 289 / 289 |

Export verifier output (`replica/Strategy2Enhanced/analysis/verify_exports.txt`, regenerable, not committed) Primary simulation export (`replica/Strategy2Enhanced/analysis/primary_local_trades.csv`, regenerable, not committed) Secondary simulation export (`replica/Strategy2Enhanced/analysis/secondary_local_trades.csv`, regenerable, not committed)

Native NinjaTrader 8.1.7.2 compile/replay is pending for both box runs. The primary portion starting in 2019 has no supplied minute data before December 2022. The comparison establishes local simulation parity for the defaults. The enabled optional-control interpretations and remaining unsupported controls are specified in [the strategy notes](../../Strategy2EnhancedIndep.md).
- 2026-11-24 orchestrator: added 'using NinjaTrader.Gui;' (PropertyEditorAttribute) after a CS0246 compile failure on a7-max; no logic change.
