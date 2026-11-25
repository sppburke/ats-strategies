# Strategy 159 replication findings

> **Native results (2026-11-24).** This is the research record as the research pass wrote it, before the NinjaTrader runs. The class was then compiled and run natively: see *Native verification* in [Strategy159Indep.md](../../Strategy159Indep.md). Where the text below calls native runs pending, or gives a verdict, it predates those results.

## Outcome

**Exact candidate.** Reading BO reproduces every field and byte of the 78-trade secondary export in an autonomous local simulation. It returns the same $5,760 before costs. The primary export has 250 trades and $5,490 before costs. Every primary entry predates the local minute file. The selected reading is consistent with the primary run's later silence given the prior closed outcomes. NinjaTrader 8.1.7.2 compilation and both native comparisons remain pending.

Secondary SHA-256 for both the keyed CSV and locally generated CSV (`replica/Strategy159/analysis/secondary_replay.csv`, regenerable, not committed):

`b2663bb2015c0ff88c158258d9c27c53c07ad8423bfa712446e817be1d88444e`

## Oracle census

| Observation | Primary `doc_Strategy159_LIC` | Secondary `key_Strategy159_LIC_key` |
|---|---:|---:|
| Analyzer request | NQ DEC26, 5-minute, 01/01/2019–11/13/2026 | NQ 12-26, 5-minute, 11/01/2025–11/13/2026 |
| First and last entry | 2019-01-02 02:05 and 2022-04-19 02:50 | 2025-11-03 02:05 and 2026-11-09 02:05 |
| All rows and active session dates | 250 across 98 dates | 78 across 35 dates |
| Long / short | 105 / 145 | 42 / 36 |
| `TrendLong` / `TrendShort` | 44 / 46 | 3 / 9 |
| `RangeLong` / `RangeShort` | 61 / 99 | 39 / 27 |
| `Sell` / `Buy to cover` / `Stop loss` / `Profit target` | 103 / 143 / 3 / 1 | 42 / 33 / 2 / 1 |
| 05:05 exits | 54 | 29 |
| One-bar holds | 191 | 43 |
| Same-stamp opposite entries after an exit | 49 | 8 |
| Same-side re-entry five minutes after an exit | 84 | 30 |
| Quantity and $ per point | One contract in every row, $20 per point | One contract in every row, $20 per point |
| Net before costs | $5,490 | $5,760 |

The full clock spread, weekdays, hold distributions and all stop rows are in the census. Both runs' Analyzer total counts agree with their headerless CSVs. All 43 allowed panel and Analyzer fields were compared. Only From and the typed instrument string differ, and the canonical trade instrument is `NQ DEC26` in both exports. Census and filtered settings comparison (`replica/Strategy159/analysis/census.txt`, regenerable, not committed)

## Evidence and measurements

- The Strategy 159 post specifies EMA direction, a momentum-confirmed breakout, a range reversal playbook, current-volatility stops and condition-filed outcomes, with incomplete exact rules. Strategy 90 provides matching defaults for all 19 non-window inputs and uses the exact four observed entry names. Its source distinguishes a raw classifier and the weighted classifier used for orders and documents the earlier three-bar confirmation count. [159 post:86–115](../../../content/strategy-descriptions/2026-09-16-automated-trading-strategy-159-the/index.md#L86), [deployment audit:67](../../../KEY-FREE-DEPLOYMENT.md#L67), [workflow §3:148](../../WORKFLOW.md#L148), [open Strategy 90 source:19–195](../../../downloads/gdrive/strategy90__13jL7cMp_JLCwXxejQka2hczKIUZqEvHU/src/Strategies/Strategy90.cs#L19)
- Five-minute bars were built from end-labelled Central minutes. They span 2022-12-11 17:05 through 2026-11-13 16:00. Every secondary entry and exit stamp exists on the resulting five-minute series. All 78 entry prices and all 75 market exit prices equal the stamped bar's open to the tick.
- The literal band and strategy-specific signal routing matter. All 66 secondary range entries have the matching RSI tail below 30 or above 70 and the correct side of the Bollinger midpoint. Forty-eight are outside strict RSI 20–80. None clear the central exclusion zone calculated from the literal 20-standard-deviation band. All 12 trend entries pass predictive EMA and MACD alignment. Two also clear the preceding nine-bar extreme. Predicate census (`replica/Strategy159/analysis/inspect_signals.txt`, regenerable, not committed)
- Both trend stop fills, on 2025-11-03 and 2026-03-20, equal the rounded signal-close plus 5× ATR. The secondary range target on 2026-04-01 fills at 24,604.75, the rounded 02:10 signal bar middle band. Repeated-signal refreshing resolves the last conditional exit difference. With levels fixed at entry the 2026-11-09 oracle short would stop at 27,084.75 at 02:45. The refreshed model gives the actual 05:05 exit at 27,141.75. Signal inputs (`replica/Strategy159/analysis/inspect_signals.txt`, regenerable, not committed), exit discrepancies (`replica/Strategy159/analysis/discrepancies.txt`, regenerable, not committed)
- Conditional entries begin flat at the run start, then use actual prior exits and realized P&L. A market exit permits evaluating an opposite submission on the preceding signal bar for a same-open reversal. Conditional exits force each observed entry and score the first resulting exit against its bar, price and label. BO matches 78/78 in each test, including 77/77 consecutive entry pairs and the first entry. The free replay starts from an empty history, matches 78/78 with no extra trades, and uses no oracle orders, fills or prior outcomes.
- For export fields, high and low from the entry bar through the bar before the exit, plus both execution prices, reproduce MAE and MFE on all 78 rows. Including the exit bar gives 30/78, and including it only for protective exits gives 75/78. Formatting the independently produced fields yields the identical hash. Excursion readings and SHA-256 (`replica/Strategy159/analysis/excursions.txt`, regenerable, not committed)

## Primary-window checkpoint

The local file cannot test the primary's 250 observed fills. Its empty local interval is a separate observable. Using the primary's earlier closed outcomes as a checkpoint, BO produces zero trades after the 300-bar local warm-up, through 2026-11-13. It does so from each confirmed-regime starting state tested. No such result history is embedded in the NinjaScript.

The checkpoint assigns earlier entry signals to Mixed and attributes observed reversals to the new submission. Under the selected branch rules, a strict comparison to the current-inclusive high or low cannot activate the reactive trend branch. A literal 20-standard-deviation band lies outside the maximum possible standardized deviation of a member of the same 73-close sample, `sqrt(72)`, so the reactive range branch also cannot activate. Ignored same-side submissions that might change the historical attribution are unobservable without those earlier bars.

The recorded results under this assignment give profit factors of about 1.87405 in the trend-in-Range bucket and 0.63569 in the range-in-Trending bucket. Across the three weight contexts, the resulting trend weight exceeds 0.60. The tentative classifier therefore never requires Mixed. The local silence discriminates two otherwise plausible readings. Reactive bands interpreted in tenths generate 354 trades under BG, and the prior-high/low breakout under BR generates 1,108. Literal reactive bands and the current-inclusive tested branch reproduce zero. Checkpoint inputs and outputs (`replica/Strategy159/analysis/long_window.txt`, regenerable, not committed)

## Remaining uncertainty

- Reproduce both native Analyzer exports. The local SHA-256 result covers the secondary simulation, including excursions, while the managed order sequence and native history callback timing still need the platform comparison. The primary's pre-December 2022 entries, protective fills and excursion fields are unavailable for independent local validation.
- Readings BM, BN, BO, BR, BS, BU and BV tie on the short run. The primary silence diagnostic disfavors BR under the stated assignment. The samples leave the precise predictive price exclusion, range stop convention and some bookkeeping differences indistinguishable. BO keeps the literal reactive width, the published volatility-at-signal interpretation, the simplest tested predictive RSI path and the archive's latest-submission attribution.
- Every observed quantity is one. The archive-based cap and split code specifies an independent behavior when inputs permit more contracts, with no empirical multi-contract parity claim.
- The 5-minute Analyzer setup is the comparison target. The post's 88-minute example appears in a chart-spec placeholder. [Strategy 159 post:127–135](../../../content/strategy-descriptions/2026-09-16-automated-trading-strategy-159-the/index.md#L127)

## Reproduce the local check

From this directory, run the standard-library scripts in this order.

```sh
python3 -B analysis/census.py > analysis/census.txt
python3 -B analysis/replay.py > analysis/replay.txt
python3 -B analysis/inspect_signals.py > analysis/inspect_signals.txt
python3 -B analysis/discrepancies.py > analysis/discrepancies.txt
python3 -B analysis/long_window.py > analysis/long_window.txt
python3 -B analysis/excursions.py > analysis/excursions.txt
python3 -B analysis/report.py > analysis/report.txt
python3 -B analysis/verify_deliverables.py > analysis/verification.txt
```

## Fixed readings and scores

Each row is a fixed reading. Letter references in the descriptions indicate the parent reading. Conditional entry scores below require the timestamp, side, entry signal and size. Conditional exit scores require the first exit's timestamp, order name and price. Shared means the timestamp and side agree. Identical also checks both prices, entry signal, quantity and exit timestamp and name. The selected CSV comparison additionally verifies every other exported field. Cash is before costs.

| Reading | Entries | Exits | Sim trades | Shared | Identical | Sim net |
|---|---:|---:|---:|---:|---:|---:|
| A Archive + 02:00 <= t < 05:00 | 6/78 | 26/78 | 12 | 0 | 0 | $5,910.00 |
| B Regime state updates only inside entry window | 7/78 | 28/78 | 33 | 6 | 4 | $-7,155.00 |
| C 05:00 eligible for new orders | 6/78 | 18/78 | 8 | 0 | 0 | $6,625.00 |
| D Breakout excludes current bar | 6/78 | 26/78 | 202 | 0 | 0 | $-4,650.00 |
| E Raw classifier slopes as written in Strategy 90 | 2/78 | 16/78 | 267 | 0 | 0 | $11,905.00 |
| F Post classifier with price-point slopes and prior breakout | 0/78 | 32/78 | 296 | 0 | 0 | $5,825.00 |
| G BBStdDev in tenths (2 standard deviations) | 25/78 | 23/78 | 20 | 1 | 0 | $1,310.00 |
| H Consecutive confirmation of tentative regime | 0/78 | 30/78 | 4 | 0 | 0 | $-3,225.00 |
| I Immediate tentative regime | 0/78 | 30/78 | 0 | 0 | 0 | $0.00 |
| J Signal-close range stop uses panel ATR multiplier | 6/78 | 26/78 | 12 | 0 | 0 | $5,910.00 |
| K Signal orders retain initial stop and target | 6/78 | 27/78 | 12 | 0 | 0 | $5,910.00 |
| L Exit only on allocated opposite order | 6/78 | 26/78 | 12 | 0 | 0 | $5,910.00 |
| M Wait for flat before placing opposite entry | 3/78 | 26/78 | 12 | 0 | 0 | $5,910.00 |
| N No closed-trade history updates | 6/78 | 26/78 | 32 | 5 | 3 | $-5,615.00 |
| O Preserve pre-window indicator warm-up | 6/78 | 26/78 | 12 | 0 | 0 | $5,910.00 |
| P Range target at middle band | 6/78 | 27/78 | 12 | 0 | 0 | $5,910.00 |
| Q Raw classifier, prior breakout, bands in tenths | 3/78 | 17/78 | 453 | 0 | 0 | $42,590.00 |
| R Archive history recorded one trade late | 1/78 | 25/78 | 14 | 0 | 0 | $5,430.00 |
| S Post classifier with ranges allowed and bands in tenths | 0/78 | 26/78 | 316 | 0 | 0 | $8,590.00 |
| T Stop anchored to fill at initial ATR | 6/78 | 25/78 | 12 | 0 | 0 | $5,910.00 |
| U Bands in tenths, Mixed permits RSI extremes, middle target | 71/78 | 34/78 | 95 | 47 | 19 | $1,645.00 |
| V U with window-only state updates | 73/78 | 35/78 | 101 | 50 | 22 | $9,340.00 |
| W Bands in tenths and middle target | 25/78 | 24/78 | 20 | 1 | 0 | $1,310.00 |
| X U uses band and RSI for extremes; predictive tail inside 20..80 | 67/78 | 34/78 | 80 | 41 | 15 | $8,060.00 |
| Y X with window-only state updates | 69/78 | 35/78 | 101 | 46 | 18 | $8,210.00 |
| Z X with fixed initial levels and panel range stop | 67/78 | 53/78 | 93 | 60 | 39 | $12,035.00 |
| AA X with unweighted history | 67/78 | 34/78 | 120 | 61 | 22 | $14,790.00 |
| AB X with regime changes also flattening positions | 67/78 | 30/78 | 53 | 21 | 8 | $830.00 |
| AC U without refreshing levels | 71/78 | 35/78 | 95 | 47 | 19 | $1,645.00 |
| AD U with panel range stop | 71/78 | 52/78 | 96 | 58 | 37 | $17,725.00 |
| AE X with range signals in Range and Mixed | 67/78 | 34/78 | 91 | 47 | 14 | $14,830.00 |
| AF U with extreme RSI assigned Range, normal RSI assigned Mixed | 16/78 | 11/78 | 1072 | 32 | 2 | $48,310.00 |
| AG V with fixed middle target and signal-close stops | 73/78 | 53/78 | 92 | 54 | 36 | $9,130.00 |
| AH AG with the source's previous three-bar confirmation | 74/78 | 77/78 | 80 | 74 | 74 | $11,340.00 |
| AI AH with state updated outside the window | 72/78 | 76/78 | 66 | 58 | 53 | $10,670.00 |
| AJ AH with only allocated signals closing trades | 74/78 | 39/78 | 49 | 44 | 14 | $10,310.00 |
| AK AH with continuously refreshed levels | 74/78 | 78/78 | 80 | 74 | 74 | $11,750.00 |
| AL AG with levels refreshed on repeated signals | 73/78 | 53/78 | 92 | 54 | 36 | $9,540.00 |
| AM AG with all-hours state | 71/78 | 53/78 | 94 | 63 | 42 | $12,850.00 |
| AN AG uses source band-anchored stop with the literal width | 73/78 | 53/78 | 92 | 54 | 36 | $9,130.00 |
| AO AH with both signals permitted in Range and Mixed | 70/78 | 77/78 | 72 | 64 | 61 | $23,055.00 |
| AP AH needs the band test at outright RSI extremes | 70/78 | 77/78 | 67 | 63 | 62 | $12,260.00 |
| AQ AH with fixed 50/50 weights | 74/78 | 77/78 | 80 | 74 | 74 | $11,340.00 |
| AR AH records the previous closed result | 38/78 | 63/78 | 3 | 2 | 2 | $-1,325.00 |
| AS AH uses strictly consecutive confirmation | 44/78 | 32/78 | 53 | 32 | 2 | $16,425.00 |
| AT AG with strictly consecutive confirmation | 44/78 | 32/78 | 41 | 32 | 2 | $16,080.00 |
| AU AH with 05:00 as an eligible bar | 73/78 | 49/78 | 83 | 76 | 49 | $10,350.00 |
| AV AG uses prior highs and lows for breakouts | 73/78 | 53/78 | 138 | 54 | 36 | $-4,310.00 |
| AW AH with regime changes also flattening positions | 74/78 | 44/78 | 83 | 72 | 40 | $12,295.00 |
| AX AH allows entries only once flat | 66/78 | 77/78 | 77 | 70 | 70 | $12,010.00 |
| AY AH anchors the ATR stop to the entry fill | 74/78 | 75/78 | 80 | 74 | 72 | $11,340.00 |
| AZ AH with paired signals required for a market exit | 74/78 | 77/78 | 80 | 74 | 74 | $11,340.00 |
| BA AK performance uses the last 36 trades across all four buckets | 64/78 | 72/78 | 53 | 46 | 43 | $4,625.00 |
| BB AK files Mixed trades under Range in both playbooks | 74/78 | 78/78 | 80 | 74 | 74 | $11,750.00 |
| BC AK files Mixed trades under Trending in both playbooks | 74/78 | 78/78 | 80 | 74 | 74 | $11,750.00 |
| BD AK files both playbooks by signal family | 74/78 | 78/78 | 80 | 74 | 74 | $11,750.00 |
| BE AK files by regime at market exit | 74/78 | 78/78 | 80 | 74 | 74 | $11,750.00 |
| BF AK uses one profit factor per playbook across all regimes | 74/78 | 78/78 | 79 | 75 | 75 | $9,130.00 |
| BG AK files a same-bar reversal under the new order | 77/78 | 78/78 | 80 | 77 | 77 | $8,895.00 |
| BH AK only files exits with a flat interval before the next entry | 74/78 | 78/78 | 80 | 74 | 74 | $11,750.00 |
| BI AK uses a raw-regime context for weights | 74/78 | 78/78 | 80 | 74 | 74 | $11,750.00 |
| BJ AK uses a raw-regime context for filing | 61/78 | 77/78 | 79 | 68 | 68 | $6,690.00 |
| BK AK uses raw-regime contexts for weights and filing | 50/78 | 63/78 | 35 | 35 | 35 | $285.00 |
| BL AK uses the literal source band width for the stop | 74/78 | 78/78 | 80 | 74 | 74 | $11,750.00 |
| BM BG uses literal bands for reactive range alerts | 78/78 | 78/78 | 78 | 78 | 78 | $5,760.00 |
| BN BG uses literal bands and bypasses the zone for predictive range | 78/78 | 78/78 | 78 | 78 | 78 | $5,760.00 |
| **BO BN files P&L under the latest entry submission** | 78/78 | 78/78 | 78 | 78 | 78 | $5,760.00 |
| BP BG files P&L under the latest entry submission | 74/78 | 78/78 | 80 | 74 | 74 | $11,750.00 |
| BQ BN uses per-playbook profit factors | 76/78 | 78/78 | 77 | 74 | 74 | $15,085.00 |
| BR BN uses the prior nine highs and lows for trend breakouts | 78/78 | 78/78 | 78 | 78 | 78 | $5,760.00 |
| BS BN uses the band midpoint as the only predictive price filter | 78/78 | 78/78 | 78 | 78 | 78 | $5,760.00 |
| BT BN preserves actual entry attribution | 75/78 | 78/78 | 79 | 74 | 74 | $11,235.00 |
| BU BN files P&L under the latest submission and uses band-edge range stops | 78/78 | 78/78 | 78 | 78 | 78 | $5,760.00 |
| BV BG divides the dead zone by ten for predictive alerts only | 78/78 | 78/78 | 78 | 78 | 78 | $5,760.00 |
| BW BN uses alternative filing under latest submission and global window | 43/78 | 56/78 | 50 | 43 | 41 | $5,000.00 |
| BX BN uses latest submission with raw regime selected for weighting | 75/78 | 78/78 | 79 | 74 | 74 | $11,235.00 |

### Primary checkpoint and excursion readings

| Reading | Score |
|---|---|
| BG with the conditional primary history | 354 generated versus 0 observed, same across four initial regimes |
| BM with the conditional primary history | 0 generated versus 0 observed, same across four initial regimes |
| BN with the conditional primary history | 0 generated versus 0 observed, same across four initial regimes |
| BO with the conditional primary history | 0 generated versus 0 observed, same across four initial regimes |
| BP with the conditional primary history | 359 generated versus 0 observed, same across four initial regimes |
| BR with the conditional primary history | 1108 generated versus 0 observed, same across four initial regimes |
| BS with the conditional primary history | 0 generated versus 0 observed, same across four initial regimes |
| BU with the conditional primary history | 0 generated versus 0 observed, same across four initial regimes |
| BV with the conditional primary history | 0 generated versus 0 observed, same across four initial regimes |
| BO excursion scope: before exit bar | MAE 78/78, MFE 78/78, both 78/78; market 75/75, protective 3/3 |
| BO excursion scope: including exit bar | MAE 55/78, MFE 50/78, both 30/78; market 30/75, protective 0/3 |
| BO excursion scope: protective exit includes exit bar | MAE 76/78, MFE 77/78, both 75/78; market 75/75, protective 0/3 |
| BO excursion scope: entry close then before exit bar | MAE 26/78, MFE 29/78, both 19/78; market 18/75, protective 1/3 |
| BO excursion scope: close prices before exit bar | MAE 2/78, MFE 2/78, both 0/78; market 0/75, protective 0/3 |

The per-reading parameters and complete conditional and free-running details are retained in [replay.py](analysis/replay.py), scores.json (`replica/Strategy159/analysis/scores.json`, regenerable, not committed), and replay_details.json (`replica/Strategy159/analysis/replay_details.json`, regenerable, not committed).
