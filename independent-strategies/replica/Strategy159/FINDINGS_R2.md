# Strategy159Indep round 2

> **Native results (2026-11-24).** This is the research record as the research pass wrote it, before the NinjaTrader runs. The class was then compiled and run natively: see *Native verification* in [Strategy159Indep.md](../../Strategy159Indep.md). Where the text below calls native runs pending, or gives a verdict, it predates those results.

**Exact candidate.** The revised strategy anchors range stops at the outer Bollinger band and applies the panel's ATR multiplier outward from that band. Free-running Python replays on the supplied NinjaTrader bars match both keyed exports byte-for-byte. The revised source still needs a native NinjaTrader 8.1.7.2 compile and Analyzer run. [Strategy159Indep.cs](../../Strategy159Indep.cs#L347) · Replay results (`replica/Strategy159/analysis_r2/replay.txt`, regenerable, not committed)

| Native run directory | Analyzer window | Original native result | Revised local prediction |
|---|---|---|---|
| `rep_Strategy159Indep_Min5_v3_0` | 2019-01-01 through 2026-11-13, NQ DEC26, 5 minutes | 182 vs. 250 trades, 71 matching entries by time and side, 69 exact trades | Identical, 250/250 rows, $5,490 gross P&L |
| `rep_Strategy159Indep_Min5_v3_1` | 2025-11-01 through 2026-11-13, NQ 12-26, 5 minutes | Byte-identical, 78 trades | Identical, 78/78 rows, $5,760 gross P&L |

## First divergence

The long native run matches keyed rows 0–20 in full. At row 21, both runs enter one `RangeShort` at 11,303.00 on April 12, 2019 at 03:20 Central. The candidate exits with `Stop loss` at 04:00 for −$310. The keyed trade exits with `Buy to cover` at 05:05 for −$200. Rows 22–52 also match in full. Row 53 is the first entry-side divergence. Native comparisons (`replica/Strategy159/analysis_r2/scores.json`, regenerable, not committed)

| Central close label | NinjaTrader bar | Evidence |
|---|---:|---|
| 03:15 | 19648 | Both submit the short. The signal closes at 11,303.00 with ATR 3.10433, Bollinger middle 11,288.58219 and upper band 11,359.83831. The candidate's close plus 5 × ATR yields a stop of 11,318.50. Upper band plus 5 × ATR yields 11,375.25. Both prices are tick-rounded. |
| 03:20 | 19649 | The next bar opens at 11,303.00 and both entries fill. The replay enters the confirmed Range regime at this close and the stop stays at its original level through 04:00. |
| 04:00 | 19657 | The open is 11,314.75 and the high is 11,322.00. The high crosses the candidate's 11,318.50 stop and stays below the band-based stop. |
| 05:00–05:05 | 19669–19670 | The time filter submits the market cover at 05:00. The 05:05 bar opens at 11,313.00 and the cover fills there. |

Bar trace (`replica/Strategy159/analysis_r2/bar_trace.json`, regenerable, not committed) · [NinjaTrader NQ bars](../../../../ats-strategies-backtests/2026-11-24-replication/_data/bardump/NQ_Minute5_20190101.csv#L19650)

## Why the August direction flips

The April exit changes one realized loss from $310 to $200 in the range-in-trending performance bucket. At the August 12, 2019 03:55 signal close (bar 42725), both replays transition from Bearish to Mixed and raise the same alerts. The close of 11,267.50 is below EMA 20 at 11,304.54 and EMA 50 at 11,318.15. MACD is −16.77 against a signal line of −10.75, which triggers `TrendShort`. RSI is 14.95, below the panel's oversold level of 20, which triggers `RangeLong`.

The allocation still uses the weight computed from the preceding Bearish regime. Its range profit factor is 0.971591 with the candidate stop and 1.036364 with the band stop. The corresponding trend weights are 0.507205 and 0.491071. With one contract available, the first weight allocates it to `TrendShort` and the second allocates it to `RangeLong`. Both orders fill at 11,267.25 on the 04:00 bar. The trade exits at 11,269.25 on the 04:05 bar, for −$40 on the original short and +$40 on the revised long. The revised replay also submits the keyed short reversal at the 04:00 close. Bar trace (`replica/Strategy159/analysis_r2/bar_trace.json`, regenerable, not committed) · [NinjaTrader NQ bars](../../../../ats-strategies-backtests/2026-11-24-replication/_data/bardump/NQ_Minute5_20190101.csv#L42727)

## Readings and scores

The open Strategy 90 source measures range stops outward from the lower or upper band by 3 × ATR. Its exposed range multiplier is 5, which agrees with the Strategy 159 Analyzer panel. The Strategy 159 post specifies volatility-scaled stops and leaves the anchor open to interpretation. Both literal-band readings scored identically. The selected reading uses the documented band anchor and retains the existing configurable panel multiplier. [Strategy 90 order code](../../../downloads/gdrive/strategy90__13jL7cMp_JLCwXxejQka2hczKIUZqEvHU/src/Strategies/Strategy90.cs#L435) · [Strategy 90 inputs](../../../downloads/gdrive/strategy90__13jL7cMp_JLCwXxejQka2hczKIUZqEvHU/src/Strategies/Strategy90.cs#L67) · [Strategy 159 post](../../../content/strategy-descriptions/2026-09-16-automated-trading-strategy-159-the/index.md#L86)

Scores show generated trades, entries matching by timestamp and side, then exact trades. An exact trade also matches signal, quantity, entry price, exit timestamp, exit name and exit price. Byte equality covers the ordered CSV and every field, including excursions.

| Fixed reading | 2019–2026 vs. 250 oracle trades | 2025–2026 vs. 78 oracle trades | Byte-identical runs |
|---|---:|---:|---|
| Round-one C# with signal-close ATR stops and refresh | 182 / 71 / 69 | 78 / 78 / 78 | Short |
| Signal-close protection fixed at entry, from the post's at-entry wording | 681 / 122 / 118 | 78 / 78 / 77 | Neither |
| Fill-anchored ATR stop, the other at-entry price reading | 182 / 71 / 69 | 78 / 78 / 75 | Neither |
| Literal band edge plus outward 3 × ATR, from Strategy 90 | 250 / 250 / 250 | 78 / 78 / 78 | Both |
| **Literal band edge plus outward panel 5 × ATR** | **250 / 250 / 250** | **78 / 78 / 78** | **Both** |
| Band edge for stops only with the earlier tenths interpretation of BBStdDev, plus outward panel 5 × ATR | 211 / 83 / 75 | 81 / 63 / 59 | Neither |

Machine-readable scores (`replica/Strategy159/analysis_r2/scores.json`, regenerable, not committed) · [First-round fixed readings](../../../../ats-strategies-backtests/2026-11-24-replication/Strategy159/FINDINGS.md)

## Verification and limits

The model starts each Analyzer window with empty trade history and seeds indicators from the first supplied bar in that window. It recreates both original native candidate CSVs byte-for-byte before scoring the revision. The long replay uses all 554,928 supplied bars from January 1, 2019 at 17:05. The short replay starts at the November 2, 2025 session open and uses 73,035 bars. Oracle exports are used for comparisons. The simulator generates the fills, P&L, and excursions from the bars and its own closed-trade history. [Replay script](analysis_r2/replay.py)

| Revised replay | SHA-256, shared with keyed export |
|---|---|
| Long window (`replica/Strategy159/analysis_r2/rep_Strategy159Indep_Min5_v3_0_replay.csv`, regenerable, not committed) | `82dcf0b31b85976e7bc70c6b8ef93db2ac9c40ee79b2e28baf4a46d8f543012b` |
| Short window (`replica/Strategy159/analysis_r2/rep_Strategy159Indep_Min5_v3_1_replay.csv`, regenerable, not committed) | `b2663bb2015c0ff88c158258d9c27c53c07ad8423bfa712446e817be1d88444e` |

Both oracles have zero realized range-stop exits, so the observations cannot distinguish the 3 × and 5 × offsets beyond the literal band. All exported quantities are one contract. Native execution of the revised source and parity for other settings are unverified.

Run from this directory with Python 3.

```sh
python3 -B analysis_r2/replay.py > analysis_r2/replay.txt
```
