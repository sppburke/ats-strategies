# Strategy 115 replication findings

> **Native results (2026-11-24).** This is the research record as the research pass wrote it, before the NinjaTrader runs. The class was then compiled and run natively: see *Native verification* in [Strategy115Indep.md](../../Strategy115Indep.md). Where the text below calls native runs pending, or gives a verdict, it predates those results.

## Result

**Exact candidate for the audited defaults.** Run the open Strategy 3 decision at each eligible close: enter or reverse long when `IsRising(PFE(Close, 14, 10))` is true, otherwise enter or reverse short. Wrap the direction decision in the 12:30–16:00 Central signal window and let NinjaTrader manage reversals and session close. The fixed reading matches **all 4,280 signed entries** in locally available NQ, ES, YM and RTY samples. [Strategy115Indep.cs](../../Strategy115Indep.cs) implements it with native PFE and order handling.

The published Strategy 115 material identifies the family, window, direction and series without a formula. The July table puts Strategy 3 in the same Trend & Momentum category, and its open source publishes the PFE periods and rising/falling rule. The locally available directional match includes every reversal as well as every initial entry. The [fixed readings](analysis/READINGS.md) were written down before scoring. No numeric parameter was fitted, and no compiled build internals were opened. [July deployment table:5](../../../downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt#L5), [Strategy3.cs:62](../../../downloads/gdrive/copy-of-strategy-3-nt8__1vUfvfZA53IoK9kMC0rOesBmFYrhEpxaX/src/Strategies/Strategy3.cs#L62), [Strategy3.cs:75](../../../downloads/gdrive/copy-of-strategy-3-nt8__1vUfvfZA53IoK9kMC0rOesBmFYrhEpxaX/src/Strategies/Strategy3.cs#L75).

## What is in the oracle

The primary Analyzer run is NQ DEC26, Minute 73, 2019-01-01 through 2026-11-13, instrument trading hours. The export is headerless. The census retains trade #0 and all 2,259 rows.

| Primary item | Count or value |
|---|---:|
| Total realized P&L before costs | +$70,630 |
| Quantity and point value | 1 contract, $20 per point |
| Longs named `Buy` | 1,147 |
| Shorts named `Sell short` | 1,112 |
| Dates with a first entry | 1,959 |
| One trade / two trades per entry date | 1,659 / 300 |
| Trades entered 14:54 | 1,959, of which 1,005 long and 954 short |
| Trades entered 16:00 | 300, of which 142 long and 158 short |
| Exits named `Close position` at 16:00 | 300 |
| Exits named `Exit on session close` at 16:00 | 1,959 |
| Elapsed time from entry stamp to exit stamp | 66 minutes for 1,959 trades, 0 minutes for 300 |
| Trade rows by weekday, Mon–Fri | 420 / 470 / 478 / 454 / 437 |

All 300 `Close position` exits are paired with an immediate entry in the opposite direction at the same time and price. All 300 re-entries exit on their fill bar. Exits therefore require a state rule which can reverse an already held position. There are no separate stops or targets in the trade names.

The 17:00 Central session origin predicts closes at 12:28, 13:41, 14:54 and 16:00. The last interval ends at the trading-hours boundary. The first opportunity comes at the 13:41 close, with the entry at the 14:54 bar's open and stamped 14:54. The 14:54 close can signal a reversal at the 16:00 bar's open. On 2025-08-29 the local NQ series consists of only three bars for that session, at 18:13, 19:26 and 16:00. None permits a default-window entry. analysis/census.txt (`replica/Strategy115/analysis/census.txt`, regenerable, not committed), analysis/verify.txt (`replica/Strategy115/analysis/verify.txt`, regenerable, not committed).

The audit selector used `<ATSFIT>` for each fit instrument. The actual contracts and row counts come from the trade exports, across 18 recorded fit directories. The unsuffixed fit run is ES and is byte-identical to the suffixed ES audit. The NQ fit run is byte-identical to the primary audit. The grain runs use their own instrument trading hours, with entries stamped 13:20 and only native session-close exits.

| Fit instrument | Trades | Fit instrument | Trades |
|---|---:|---|---:|
| ES (unsuffixed and ES runs) | 2,308 each | SI | 2,178 |
| 6B | 2,123 | YM | 2,308 |
| 6E | 2,125 | ZB | 2,138 |
| 6J | 2,135 | ZC | 1,947 |
| CL | 2,110 | ZN | 2,105 |
| GC | 2,211 | ZS JAN27 | 1,950 |
| HG | 2,126 | ZW | 1,951 |
| NG | 2,048 | NQ | 2,259 |
| RTY | 2,253 | | |

## Fixed readings and NQ scores

The primary local score covers entries between 2023-01-04 12:28 and 2026-11-13 16:00 Central, with the first 300 aggregated bars reserved for warmup. There are 959 first entries, 124 reversals and 835 decisions to hold the first position through the terminal bar. Conditional tests set the live position or flat state from the keyed trade history. For each next-entry prediction, the model starts from the previous keyed trade and predicts a fill stamp and side. Conditional exit requires the observed name, time and price on the oracle's own entry and position. Free run carries its own state and uses no oracle fills or directions.

| Reading | First entry / 959 | Reversal / 124 | Hold / 835 | Next entry / 1,082 | Exit / 1,083 | Free-run size | Signed matches | Exact executions | Sim net |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Candle body | 635 | 119 | 463 | 753 | 705 | 1,460 | 700 | 429 | −$60,570 |
| Close vs previous close | 635 | 119 | 462 | 753 | 704 | 1,458 | 700 | 429 | −$57,510 |
| Close vs session open | 692 | 60 | 608 | 751 | 791 | 1,041 | 708 | 609 | −$7,905 |
| Close vs close 14 bars ago | 725 | 73 | 660 | 797 | 856 | 1,057 | 757 | 682 | +$18,675 |
| **Open Strategy 3, PFE(14, 10) slope** | **959** | **124** | **835** | **1,082** | **1,082** | **1,083** | **1,083** | **1,082** | **+$47,390** |
| PFE(14, 10) sign | 541 | 60 | 512 | 601 | 695 | 1,008 | 548 | 484 | +$52,880 |
| Open Strategy 6, PFE DoubleStochastics 90/10 and price DoubleStochastics slope | 355 | 10 | 831 | 365 | 964 | 470 | 363 | 338 | −$27,275 |
| Latch last open Strategy 6 direction | 668 | 41 | 622 | 709 | 786 | 1,010 | 673 | 588 | −$63,290 |
| PFE DoubleStochastics(10) vs 50 | 781 | 54 | 732 | 835 | 909 | 1,024 | 799 | 727 | +$74,530 |
| Price DoubleStochastics(10) vs 50 | 771 | 73 | 716 | 843 | 912 | 1,045 | 793 | 719 | +$6,030 |
| Open Strategy 1, LinReg(14) crosses VWMA(14) | 148 | 8 | 822 | 156 | 953 | 265 | 156 | 147 | +$16,610 |
| LinReg(14) vs VWMA(14) level | 687 | 53 | 663 | 740 | 839 | 1,048 | 695 | 619 | +$60,400 |
| LinReg(14) slope | 684 | 56 | 649 | 740 | 828 | 1,028 | 694 | 623 | +$50,970 |

| Execution and controls | NQ match |
|---|---:|
| Check window on signal-bar close | 1,083/1,083 eligible |
| Check window on fill timestamp | 959/1,083 eligible |
| Entry price from next bar's open | 1,083/1,083 |
| Entry price from signal bar's close | 253/1,083 |
| Managed reversal at next open, native session close at last close | 124/124 reversal exits and 958/959 native close exits |
| Hold every oracle position until session close | 958/1,083 exit tuples |
| MAE/MFE over held bars, excluding the reversal fill bar | 1,082/1,083 full comparable rows |
| Same with the reversal exit open included | 1,082/1,083 full comparable rows |
| MAE/MFE through the entire reversal fill bar | 995/1,083 full comparable rows |
| Lifetime cumulative and session-reset cap readings | Both nonbinding on 2,259 primary trades |

The RTY sample distinguishes the first two excursion readings. Including the reversal exit open gives 111/111 reversal excursion matches, versus 110/111 when excluded. Prices and labels use native NinjaTrader execution in the strategy itself, which leaves MAE and MFE calculation to the platform. analysis/model.txt (`replica/Strategy115/analysis/model.txt`, regenerable, not committed), analysis/verify.txt (`replica/Strategy115/analysis/verify.txt`, regenerable, not committed).

## Free-running verification

Signed entry recall and precision are both 100% in each sample. Exact execution requires entry/exit stamps and prices, direction, order labels and quantity. Full comparable rows additionally require P&L, commission, MAE, MFE and points. The latter fields are compared after normalization to eight decimal places for floating-point serialization, so these are field comparisons.

| Oracle | Local trades | Conditional next entry | Exact execution | Full comparable row | Simulated / keyed net |
|---|---:|---:|---:|---:|---:|
| Primary, NQ | 1,083 | 1,082/1,082 | 1,082 | 1,082 | +$47,390 / +$47,690 |
| ES fit | 1,118 | 1,117/1,117 | 1,117 | 1,117 | −$3,137.50 / −$3,062.50 |
| YM fit | 1,113 | 1,112/1,112 | 1,112 | 1,112 | −$4,265 / −$4,210 |
| RTY fit | 966 | 965/965 | 966 | 965 | +$14,590 / +$14,590 |

The shorter NQ audit, simulated independently from 2025-11-01 after its own 20-bar warmup, matches 291/291 signed entries and 290/291 execution tuples. P&L is +$7,350 simulated and +$7,650 keyed. The November 3, 2025 fill appears only in the long-window run because its signal precedes the short run's first eligible bar.

All primary differences occur on the final trade, a long on 2026-11-13. It enters on the 16:00-labelled bar at 28,073.75 and exits at 27,927.25 in the oracle. The local 1-minute file ends at 15:59 at 27,912.25, which leaves the simulated exit 15 points below the oracle and reduces net by $300. Its local excursion is also wider than the oracle's. The terminal-bar recording or fill-processing difference remains unverified. ES and YM have a close and excursion discrepancy on the same final date. RTY has the same close price but one MAE discrepancy, also on the last date. The native replay needs to check the endpoint across those four instruments. analysis/verify.txt (`replica/Strategy115/analysis/verify.txt`, regenerable, not committed).

## Remaining scope

- All pre-2023 NQ rows and the other fit instruments require native replay. The [replay matrix](../../../../ats-strategies-backtests/2026-11-24-replication/Strategy115/RESULT.json) carries all 20 requested runs and resolves each fit selector to its actual contract. The source has undergone local static checks. A native NinjaTrader 8.1.7.2 build and SHA-256 export comparison are pending.
- The primary oracle's full-run realized P&L remains between −$13,225 and +$100,350, with intraday realized P&L between −$13,120 and +$12,365. The audited ±$50 million caps are nonbinding. The independent uses the cumulative realized P&L latch described in the May guide and the July correction table. The July article calls them daily caps. A binding-cap keyed run would be needed to test reset and flatten behavior. Nondefault window boundaries, filter toggles and directional blocking follow open family precedent and need alternate keyed runs for verification. [Wave 3 guide:284](../../../downloads/gdrive/w3-experiment-guide-4__1fIE8HIzzrtz8zPZiX9ZewtI_fxcVRGpK/W3_Experiment_Guide-4.txt#L284), [July correction table OCR:5](../../../data/ocr/9b0b88d70d2baac674274019c995537ff97e55db14e21e9684f98c8dce818654.txt#L5), [open Strategy1_Enhanced.cs:78](../../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy1_Enhanced.cs#L78).

## Process disclosure

An early tool excerpt from the archived replay report displayed a truncated fingerprint from an unrelated replication. It played no part in the tests and is excluded from the artifacts. The task's hard rule invalidates this run as a compliant replication. The exact-candidate label records the technical fidelity measured by the supplied scripts.


> **Orchestrator's note (2026-11-24).** The *void* or *blocked* status above is procedural, not a finding about the strategy. While reading an earlier revision of [replay/RESULTS.md](../../replay/RESULTS.md), the agent saw a 12-character prefix of the SHA-256 hash of the reader's license key, which that file then printed. The prefix is not the key and was not used. The class contains no license logic, and the line has since been removed from the document and from the repository's history. The class was then compiled and run in NinjaTrader against the keyed build's own exports; the outcome is in the *Native verification* table of [Strategy115Indep.md](../../Strategy115Indep.md).