# ATS 210 Round 2

> **Native results (2026-11-24).** This is the research record as the research pass wrote it, before the NinjaTrader runs. The class was then compiled and run natively: see *Native verification* in [Strategy210Indep.md](../../Strategy210Indep.md). Where the text below calls native runs pending, or gives a verdict, it predates those results.

**Exact-candidate at the four audited settings.** The revised rules reproduce all four oracle CSVs byte for byte in the Python replay, including MAE, MFE, order labels and row indices. The revised C# still needs a native NinjaTrader 8.1.7.2 compile and Analyzer rerun.

| Native run directory | Round 1 native rows matching the oracle / exported rows | Revised replay | Expected native result |
|---|---:|---:|---|
| `rep_Strategy210AIndep_Min1_v3_0` | 11,688 / 11,698 | 11,697 / 11,697 | Byte-identical |
| `rep_Strategy210BIndep_Min1_v3_1` | 11,553 / 11,555 | 11,555 / 11,555 | Byte-identical |
| `rep_Strategy210AIndep_Min1_v3_2` | 1,371 / 1,371 | 1,371 / 1,371 | Byte-identical, as in Round 1 |
| `rep_Strategy210BIndep_Min1_v3_3` | 1,342 / 1,342 | 1,342 / 1,342 | Byte-identical, as in Round 1 |

Round 1 row comparison aligns entries by timestamp and side and ignores the row index. The revised replay also compares the serialized row indices and line endings.

The replay uses NinjaTrader's NQ dump through December 30, 2022, then the supplied local NQ series through November 13, 2026. The 19,312 overlapping timestamps and OHLC bars agree. The script reads allowlisted Analyzer fields and uses the standard Wilder ATR(14) and the panel's bracket multipliers. ATS documents four NQ ticks per point. The author's open Strategy 253 illustrates clamping a stop to a minimum execution unit. A one-tick floor and a one-quoted-point floor are fixed unit readings. The 210 exports distinguish them. [Round 1 findings](../../../../ats-strategies-backtests/2026-11-24-replication/Strategy210/FINDINGS.md), [ATS 210 published description](../../../content/strategy-descriptions/2026-10-08-automated-trading-strategy-210-the/index.md#L114), [ATS NQ point and tick units](../../../content/ats-research/2022-01-29-futures-margin-what-is-it-and-how/index.md#L62), [open stop-floor example](../../../downloads/gdrive/strategies-251-252-253__1GA6KaO5jjuoiNgIEXS8hXkpHqnirC-Xe/src/Strategies/Strategy253.cs#L213), [archived NinjaTrader ATR](../../../downloads/gdrive/strategy89__1wE8-1Phz_hTlCsUxb8f2u-gmrLn7jpf0/src/Indicators/@ATR.cs#L40).

## First native divergence in each long run

- **A, February 18, 2019 at 10:24 Central.** The 10:23 close (bar 45,857) had net displacement +1.50, normalized activity 0.574680, and ATR 0.870049. The long filled at the 10:24 open of 10,772.00. Round 1 rounded the 1× ATR distance to 0.75 and stopped at 10,771.25 on that bar. Its low of 10,771.00 also reached the one-point stop, exactly the oracle fill.
- **B, November 28, 2019 at 11:34 Central.** The 11:33 signal (bar 319,816) had net +1.00, activity 0.576833, and ATR 0.541752. The long filled at 12,068.00. The candidate's 1.5× ATR rounded to 0.75, giving 12,067.25. The fill bar's low of 12,067.00 reached the one-point stop in the oracle.

## Other native differences

All dates and times below are in Central time. The complete bars and both versions of each trade appear in diagnose.out (`replica/Strategy210/analysis_r2/diagnose.out`, regenerable, not committed).

| Run and entry | Bar-level explanation |
|---|---|
| A Feb 18, 2019 11:12 | The 11:11 ATR rounded the short stop to 0.50 points. The 11:12 high of 10,772.25 reached both 10,771.25 and the oracle stop at 10,771.75. |
| A May 8, 2019 10:02 | The 10:01 signal follows a competing target and consumes the sixth daily slot without a fill in the selected historical reading. The candidate long at 11,351.25 and same-bar stop at 11,342.00 are absent from the oracle. The next section gives the preceding bars. |
| A Jul 4, 2019 10:59 | The 11:05 bar opened at 11,545.75 and reached 11,546.50. The short stop fills at 11,546.00 with the point floor. |
| A Jul 4, 2019 11:06 | The 11:13 low of 11,545.25 hits Round 1's stop and leaves the 11,545.00 stop live. That close reverses net displacement to −0.50, so the flow exit fills at the 11:14 open of 11,545.50. |
| A Nov 28, 2019 09:54 | The 09:55 low of 12,058.50 reaches the one-point stop, 0.25 below Round 1's fill. |
| A Nov 28, 2019 10:26 | The fill bar reaches 12,060.25. The revised stop at 12,060.00 first fills on 10:27. |
| A Nov 28, 2019 11:00 and 11:01 | The 11:00 low of 12,064.25 triggers the old stop. Its activity is 0.643914, so the candidate enters again at 11:01 and uses its sixth slot. The revised stop at 12,064.00 holds the original position through 11:01 and fills at 11:06. |
| A Nov 28, 2019 11:11 | The fifth position has closed. The 11:10 close passes with net +2.00 and activity 0.587902, so the remaining slot fills at 12,067.25 at 11:11. The 11:21 close reverses the net and the exit fills at 12,067.75 at 11:22. The early session closes at 12:00. |
| A Feb 17, 2020 10:55 | The 10:59 high of 13,263.00 reaches the old short stop, 0.25 below the revised stop. Net turns +0.25 at 10:59 and `NS_FlowBreak` fills at the 11:00 open of 13,263.00. |
| B Nov 28, 2019 11:35 | The 11:34 ATR is 0.574484. The 11:41 high of 12,068.00 reaches the one-point short stop, 0.25 above the old fill. |

## Historical target competition

On May 8 at 09:59, A's fourth long opened at 11,308.25 and a net reversal of −12.00 at that close submitted `NS_FlowBreak`. The 10:00 bar opened at 11,303.50 and the exit filled there. Its high of 11,338.25 also crossed the prior 11,334.50 target. The old stop was 11,301.75, below the bar's low of 11,302.50. At the 10:00 close a qualifying long signal used slot five under the existing target-conflict rule. The 10:01 bar opened at 11,336.50, past the same target, and closed with another qualifying long signal at activity 1.004233. The selected reading blocks that retry and charges its own slot. That accounts for four fills on a day with realized P&L of −$390 and a six-attempt cap.

On March 8, 2024, B gives a control for the retry. The 10:27 low of 20,953.75 crossed the old short target of 20,955.00 during the market exit bar. The 10:28 open of 20,958.00 is above the short target. The next qualified signal is free to fill at 10:29, using slot six. A second charge on every target collision loses this trade. A competing target on February 27, 2019 at 12:24 also uses B's final slot. Suppressing A's May retry without counting it produces an extra 10:03 trade.

November 6, 2019 exposes a native behavior needed to validate the replay. Both classes were long from 10:32 at 11,812.00 and exited at the 10:45 open of 11,816.75 after net turned −1.00 at 10:44. The exit bar ranged from 11,801.25 to 11,827.75, crossing both strategies' old stops and both targets. Activity 0.576650 and net −13.00 would allow a short from that close. Both Round 1 native exports lack the 10:46 entry. Counting the suppressed attempt exhausts A's cap and leaves B one slot, filled at 10:49 from the next passing close. Including target competition on this kind of dual hit makes the Round 1 control replay byte-identical to all four existing candidate exports.

The revised classes preserve the market exit and use the prior target to evaluate entry suppression. On the exit bar, the bar must open on the safe side of the old stop and trade strictly through the old target. On the immediately following bar, a qualifying retry uses a slot without a fill if that bar opens strictly through the same target. The once-per-eligible-close accounting follows the existing submit counter and uses the historical open and limit-fill conventions. The trade lists also admit two readings that charge another slot immediately, using either the exit-bar close through the target or an eligible signal on the preceding reversal bar. An order-event trace would distinguish the mechanisms. The selected reading charges only an eligible decision on its own bar.

## Readings and scores

Each score is exact matching rows including excursions / total predicted rows. **Bold** means that the complete predicted CSV is byte-identical to the oracle. Long oracle counts are 11,697 for A and 11,555 for B. Recent oracle counts are 1,371 for A and 1,342 for B. All readings reproduce the two recent CSVs. The complete per-run scores, recall, precision, collision events and differing values are in scores.json (`replica/Strategy210/analysis_r2/scores.json`, regenerable, not committed).

| Reading | A long | B long |
|---|---:|---:|
| round1 | 11,688 / 11,699 | 11,553 / 11,556 |
| whole-point minimum stop | 11,697 / 11,699 | 11,555 / 11,556 |
| whole-point minimum stop and target | 11,697 / 11,699 | 11,555 / 11,556 |
| minimum ATR of one point before multiplying | 11,695 / 11,699 | 11,547 / 11,556 |
| stop floor, remove target-conflict suppression | 11,697 / 11,700 | 11,554 / 11,558 |
| stop floor, suppress without counting | 11,697 / 11,700 | 11,555 / 11,558 |
| stop floor, count both orders on any target collision | 11,697 / 11,698 | 11,554 / 11,555 |
| stop floor, count collision plus marketable target at exit-bar close | 11,697 / 11,698 | 11,555 / 11,556 |
| stop floor, count collision plus marketable target at next bar open | 11,697 / 11,698 | 11,555 / 11,556 |
| stop floor, count collision plus eligible reversal signal | 11,697 / 11,698 | 11,555 / 11,556 |
| round1 with target competition when both brackets are crossed | 11,688 / 11,698 | 11,553 / 11,555 |
| stop floor and target competition when both brackets are crossed | 11,697 / 11,698 | **11,555 / 11,555** |
| stop floor and target competition even across an opening stop gap | 11,697 / 11,698 | **11,555 / 11,555** |
| stop floor, target competition including dual hits, count both orders | **11,697 / 11,697** | 11,553 / 11,553 |
| stop floor, target competition including dual hits, extra slot for close through target | **11,697 / 11,697** | **11,555 / 11,555** |
| **stop floor, target competition including dual hits, retry blocked at marketable next open (selected)** | **11,697 / 11,697** | **11,555 / 11,555** |
| stop floor, target competition including dual hits, block marketable retry without counting it | 11,697 / 11,698 | **11,555 / 11,555** |
| stop floor, target competition including dual hits, extra slot for eligible reversal | **11,697 / 11,697** | **11,555 / 11,555** |

## Reproduction

Run `python3 -B analysis_r2/replay.py` for the score ledger and `python3 -B analysis_r2/diagnose.py` for the bar evidence. The replay reconstructs excursions from bars held before the exit and the exit fill. A session-close exit also includes the final bar's range. CSV formatting is checked against all eight input exports. Both C# classes retain the Analyzer defaults and built-in ATR. Native order-event causality, the effect of `LaminarRe` and `TurbulentRe`, and behavior at unaudited parameter settings remain undetermined.
