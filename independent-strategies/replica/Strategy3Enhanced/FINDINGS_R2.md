# Strategy 3 Enhanced, Round 2

> **Native results (2026-11-24).** This is the research record as the research pass wrote it, before the NinjaTrader runs. The class was then compiled and run natively: see *Native verification* in [Strategy3EnhancedIndep.md](../../Strategy3EnhancedIndep.md). Where the text below calls native runs pending, or gives a verdict, it predates those results.

The revised class is expected to match 21 of the 22 native exports. It closes the measured gaps in 6E, 6J, CL, ES, GC, HG, RTY, SI, YM and ZW. NG still has three extra shorts on January 23, 2026 and one missing short on January 26. The old native exports for the 11 controls are byte-identical. The revised strategy has an independent Python replay or a trade-ledger regression check for each control. A native compile and new exports require the NinjaTrader host.

## First divergence in each run

Times are US Central bar-close stamps. An entry is decided on the preceding bar and filled at the open of the bar named in the trade.

| Market | First differing entry | Bar-level cause |
|---|---|---|
| 6E | 2022-10-25 13:32, bar 15697 | Four 40-tick stops have closed by 12:04. The 12:04 bar reaches 1.08015, below the fourth stop at 1.08065. The per-day floating-point sum is −999.9999999999732 and permits the extra 13:32 long. The difference of lifetime gross totals is exactly −1,000 and halts entries. |
| 6J | 2022-03-28 12:04, bar 13305 | The 10:36 high of 0.0094775 reaches the fourth short stop at 0.0094685. The strategy adds a fifth short after a raw sum of −999.9999999999593. The lifetime comparison gives −1,000. |
| CL | 2023-07-14 12:04, bar 18621 | At 10:36 the short from 43.68 reverses at 43.07. The bar falls to 41.85, through the old target at 42.88 and then the new long stop at 42.67. The old short stop at 44.08 is out of range. The oracle accepts the 12:04 short. |
| ES | 2023-01-09 10:36, bar 16510 | At 09:08 the long from 4,763.75 reverses at 4,774.50. The bar reaches 4,795.50. The old target at 4,783.75 precedes the new short stop at 4,784.50, and the old long stop at 4,753.75 is out of range. The oracle takes the 10:36 long. |
| GC | 2020-10-07 12:04, bar 7270 | At 10:36 the short from 2,546.60 reverses at 2,540.70. The low is 2,535.40, beyond the old target at 2,538.60 and the new long stop at 2,536.70. The old short stop at 2,550.60 is out of range. The oracle takes the 12:04 long. |
| HG | 2021-01-06 12:04, bar 8264 | The first long stops at 4.578 on the 09:08 bar. The second stops at 4.5465 on the 10:36 bar, whose low is 4.5325. The two $500 stops leave the raw sum at −999.9999999999786 and the new measure at exactly −1,000. The old candidate submits a 12:04 short and reverses it at 13:32. The full HG oracle contains 611 `Close position` exits. The old candidate has ten additional exits with that name. |
| NG | 2020-09-03 10:36, bar 6888 | At 09:08 the long from 7.179 reverses at 7.238. The bar reaches 7.279, beyond the old target at 7.259 and the new short stop at 7.278. The old long stop at 7.139 is out of range. The oracle takes the 10:36 long. |
| RTY | 2019-04-04 13:32, bar 1062 | At 12:04 the short from 1,871.0 reverses at 1,866.9. The bar falls to 1,861.0. The old target at 1,863.0 precedes the new long stop at 1,862.9 by a tick, and the old stop at 1,875.0 is out of range. The oracle takes the 13:32 long. |
| SI | 2019-08-01 15:00, bar 2401 | The 13:32 high of 25.405 reaches the short stop at 25.275, 40 ticks above 25.075. The old strategy sees −999.9999999999965 and takes a 15:00 long. The lifetime comparison gives −1,000 and blocks that order. |
| YM | 2021-07-16 10:36, bar 10434 | At 09:08 the long from 40,302 reverses at 40,365. The high of 40,407 reaches the old target at 40,382 and the new short stop at 40,405. The low of 40,304 leaves the old stop at 40,262 out of range. The oracle accepts the 10:36 short. |
| ZW | 2023-07-31 12:36, bar 14744 | At 11:08 the short from 920.25 reverses at 907.25. The low of 896.50 reaches the old target at 900.25 and the new long stop at 897.25. The old stop at 930.25 is out of range. The oracle takes the 12:36 short. |

The first-divergence ledger (`replica/Strategy3Enhanced/analysis_r2/native_audit.txt`, regenerable, not committed) includes the native and oracle trades and surrounding OHLC for each row.

## Implemented readings

- **Same-bar reversal stops (C8).** If the new position stops on the reversal bar and that bar penetrates the old target, keep the existing directional latch when the old stop is reachable or the old target is at or beyond the new stop. A target and stop at the same price differ under the audited settings because the stop fills on touch and the target requires penetration. When the old target is the only reachable old bracket and strictly precedes the new stop, the current signal can submit normally. All comparisons use the instrument's tick grid. An eligible opposite order or the date reset clears the latch. The observed collision ledger (`replica/Strategy3Enhanced/analysis_r2/collisions.txt`, regenerable, not committed) and the conditional scores support this order rule. Native order-event traces would be needed to establish the internal cause.
- **Daily loss (R8).** Maintain separately accumulated positive and negative closed-trade currency amounts. Compare their net against the net at the start of the Central date. At or below the panel's loss limit, halt entries through the date. This arithmetic explains both the excessive trades and the rare occasions when the oracle does continue at a displayed −$1,000. Rounding the daily sum to cents loses valid HG and SI entries. For example, on 2025-02-05 in NG, a 12:04 reversal takes the day from −$800 to −$1,150. The long already opened by that reversal hits its target at 13:32 and lifts realized P&L to −$350. The daily halt still blocks the 15:00 order. The open [Strategy 251 source](../../../downloads/gdrive/strategies-251-252-253__1GA6KaO5jjuoiNgIEXS8hXkpHqnirC-Xe/src/Strategies/Strategy251.cs#L66) shows the analogous cumulative-profit baseline and inclusive session halt. The separate gross accumulation is the fixed arithmetic reading that matches the audit.
- Python also models native behavior following a same-bar **target** on a reversal whose two old brackets were both reachable (C10). That behavior already occurs in both native exports, including the ES trade pair on 2023-02-14 at 07:40. The added case is confined to Python because NT8's managed orders already produce it. Python replay also uses the observed positive-price order eligibility for CL and the limit price for a one-tick opening penetration. These are fill-model choices. The C# still uses standard managed stops and targets.

The source uses standard PFE, preserves the original class and property schema, and keeps the same order names, quantity path and session schedule. The daily risk arithmetic and halt also apply in real time. Live behavior was outside these historical checks.

## NG residual

On 2026-01-23, the oracle has no executions. The supplied bars have all of the candidate's short fills. For the first one, PFE is falling at the 04:44 close, the 06:12 bar opens at 4.096 and the high of 4.202 reaches its 4.136 stop. The following two shorts also stop and take the day to −$1,200. The previous date ends flat and profitable in both files, so neither the loss gate nor the reversal latch explains the missing session. On January 26, PFE rises at the 04:44 close in the supplied bars. The oracle records a 06:12 short. Replay produces the other trades on that date.

Removing the complete Central date from the input eliminates the January 23 extras, recovers the 06:12 short on January 26, and introduces a 07:40 short. Removing the exchange session or retaining the bars up to the first missed fill also leaves a discrepancy. This localizes the mismatch to the missing activity and PFE input history, but the available evidence does not establish what the keyed run saw. The C# applies the same rules to every date and instrument. NG diagnostic scores (`replica/Strategy3Enhanced/analysis_r2/ng_data.txt`, regenerable, not committed)

## Scores and expected native results

The conditioned scores give the model the trades already observed at each bar and compare its next order to the oracle. That test exposes every missed decision even when a free replay would hit a loss cap before reaching it. The independent replay starts from flat and generates its own fills. Full per-run scores for each reading appear in reading_scores.json (`replica/Strategy3Enhanced/analysis_r2/reading_scores.json`, regenerable, not committed), and the selected replay and baseline are in final_scores.json (`replica/Strategy3Enhanced/analysis_r2/final_scores.json`, regenerable, not committed).

| Reading | Extra / missed conditioned decisions | Runs exact with bars |
|---|---:|---:|
| Round 1 risk and reversal latch | 1,766 / 44 | 6/17 |
| No reversal latch, gross-net risk | 403 / 1 | 2/17 |
| Strictly beyond the new stop, gross-net risk | 39 / 1 | 12/17 |
| Old target ordering plus both-old-brackets check, gross-net risk | 24 / 1 | 13/17 |
| Same stop rule plus native same-bar target behavior, raw daily risk | 1,749 / 3 | 12/17 |
| Same collision model with daily P&L rounded to cents | 7 / 20 | 14/17 |
| Same collision model with lifetime gross-net risk | 7 / 1 | 16/17 |
| Same collision model with the lifetime gross-net halt | **6 / 1** | **16/17** |

The [complete score tables](analysis_r2/summary.md) include all fixed entry and fill variants. The old native and oracle exports agree byte-for-byte after the row index on every common execution across the eleven previously diverging files.

> **Orchestrator's note (2026-11-24).** Not quite every one: on HG, 4,841 of the 4,842 shared executions agree; the 2024-11-14 13:32 long exits as `Close position` at 4.7355 in the old native export and as `Exit on session close` at 4.738 in the oracle.

| Native run | Market / bar interval | Oracle rows | Old native extra / missing | Revised replay extra / missing | Expected |
|---|---|---:|---:|---:|---|
| v3_0 | NQ 88m | 10,533 | 0 / 0 | 0 / 0 | identical |
| v3_1 | NQ 30m | 13,134 | 0 / 0 | 0 / 0 | identical |
| v3_2 | NQ 60m | 7,699 | 0 / 0 | 0 / 0 | identical |
| v3_3 | NQ 88m | 1,428 | 0 / 0 | 0 / 0 | identical |
| v3_4 | NQ 88m | 10,533 | 0 / 0 | 0 / 0 | identical |
| v3_5 | 6B 88m | 4,228 | 0 / 0 | ledger check | identical |
| v3_6 | 6E 88m | 5,157 | 2 / 1 | 0 / 0 † | identical |
| v3_7 | 6J 88m | 4,295 | 1 / 3 | 0 / 0 † | identical |
| v3_8 | CL 88m | 6,652 | 0 / 1 | 0 / 0 † | identical |
| v3_9 | ES 88m | 6,084 | 0 / 5 | 0 / 0 † | identical |
| v3_10 | GC 88m | 7,360 | 0 / 3 | 0 / 0 | identical |
| v3_11 | HG 88m | 4,842 | 135 / 1 | 0 / 0 † | identical |
| v3_12 | NG 88m | 5,868 | 4 / 5 | 3 / 1 † | 3 extra / 1 missing |
| v3_13 | NQ 88m | 10,533 | 0 / 0 | 0 / 0 | identical |
| v3_14 | RTY 88m | 9,179 | 0 / 9 | 0 / 0 | identical |
| v3_15 | SI 88m | 3,619 | 527 / 4 | 0 / 0 | identical |
| v3_16 | YM 88m | 9,520 | 0 / 12 | 0 / 0 † | identical |
| v3_17 | ZB 88m | 3,588 | 0 / 0 | ledger check | identical |
| v3_18 | ZC 88m | 3,637 | 0 / 0 | ledger check | identical |
| v3_19 | ZN 88m | 3,686 | 0 / 0 | ledger check | identical |
| v3_20 | ZS 88m | 3,899 | 0 / 0 | ledger check | identical |
| v3_21 | ZW 88m | 3,914 | 0 / 1 | 0 / 0 † | identical |

† The bar dump is missing a final-session bar on November 13, 2026. The replay comparison stops after November 12 for that run. The two native exports already match on the omitted date.

For NQ, the independent simulator serializes all 16 columns and reproduces all six export files byte-for-byte. The other independent replays also match the shared execution rows’ auxiliary fields, including MAE and MFE to cents. On 6B, ZB, ZC, ZN and ZS the native files are already identical and no market bars were supplied. The trade-ledger checks show that no immediate reversal stop in these five contracts lies beyond the old target, which is required for the new rule to release the existing latch. The new loss halt blocks none of their existing entries and never permits an entry where the old raw risk gate blocked one. Byte hashes and control checks (`replica/Strategy3Enhanced/analysis_r2/verification.txt`, regenerable, not committed)

## Reproduce the checks

Run these commands from this directory with Python 3.10 or newer.

```sh
python3 -B analysis_r2/audit.py > analysis_r2/native_audit.txt
python3 -B analysis_r2/collisions.py > analysis_r2/collisions.txt
python3 -B analysis_r2/score.py --conditional-only --output reading_scores.json > analysis_r2/reading_scores.txt
python3 -B analysis_r2/score.py --rules R0/C0 R0/C10 R6/C10 R8/C10 --output final_scores.json > analysis_r2/final_scores.txt
python3 -B analysis_r2/verify.py > analysis_r2/verification.txt
python3 -B analysis_r2/ng_data.py > analysis_r2/ng_data.txt
python3 -B analysis_r2/residuals.py --risk R8 --collision C10 6E 6J CL ES GC HG NG RTY SI YM ZW > analysis_r2/final_residuals.txt
python3 -B analysis_r2/summarize.py > analysis_r2/summary.md
```
