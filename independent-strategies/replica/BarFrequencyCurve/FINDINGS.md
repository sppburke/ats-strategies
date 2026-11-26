# ATS Bar Frequency Curve, round 2

> **Native results (2026-11-26).** In NinjaTrader 8.1.9.1, all 24 `historical_end` snapshots matched the keyed displays on all eight three-decimal scores, all eight regime labels, the banner and the footer (192/192 scores, 192/192 regimes, 24/24 banners and 24/24 footers). The class compiled there after a fix that touches only its drawing calls. [ATSBarFrequencyCurveIndep.md](../../ATSBarFrequencyCurveIndep.md)

**Verdict `exact-candidate`.** The offline reference reproduces all **192 scores**, **192 structure labels**, **24 banners**, and **24 footers** from the 24 captures. The independent NinjaScript implements the same calculation and display rules. Its compilation and replay in NT8 8.1.9.1 remain unverified. [Independent class](../../ATSBarFrequencyCurveIndep.cs), [per-date results](../../../../ats-strategies-backtests/2026-11-24-replication/indicators/R2_BFC/RESULT.json), [full score log](../../../../ats-strategies-backtests/2026-11-24-replication/indicators/R2_BFC/analysis/scores.json).

## Score calculation

For each tick size, take the last **102 closes** available as closed bars on that chart's historical load. For a lookback of (L), take (L+2) closes. In chronological order, calculate (L+1) arithmetic price changes (r_i=C_i-C_{i-1}). Pair each change with its successor and calculate Pearson correlation on the (L) pairs. The older and newer vectors each have their own mean. A constant vector gives an undefined score, shown as a dash by the independent class. The table uses three decimals and a leading sign on nonzero displays. All 192 raw predictions land inside the screenshot's three-decimal rounding cells. The nearest distance to a cell edge is approximately 0.00000575. The captures leave exact midpoint behavior open. [Author's calculation description and curve illustration](../../../content/ats-research/2026-03-18-the-bar-frequency-curve/index.md#L86).

The chart's daily anchor is **16:00 CT**. The 5-minute dump shows that timestamp for its 20 covered interior capture dates. Its final date, November 13, ends at 15:55 in the OnBarClose export. The later captures use the same session template. The native candidate records each tick series' latest `Calculate.OnBarClose` event, so secondary scores can advance after the last primary callback. There are no equal-time 16:00 tick endpoints in these captures. [Minute export](../../../../ats-strategies-backtests/2026-11-24-replication/_data/bardump/NQ_Minute5_20190101.csv), [BarDump source](../../../../ats-strategies-backtests/2026-11-24-replication/_tools/BarDump.cs).

On the 23 capture dates within the long tick exports, all eight sizes end the session on the same trade timestamp and each file continues into the next session. In 151 of those 184 terminal rows, volume is lower than the bar's required tick count, directly identifying a partial bar. The shared endpoint plus the following session identifies the row that is absent from the date-limited OnBarClose view. Dropping that row reproduces all 184 scores on those dates. On November 24 the eight files end before a common session-end trade and include no subsequent session. Their final rows already give the eight matching scores. Dropping an extra row that day gives zero matches. This accounts for the end-of-file difference with one fixed export rule. [Market data and endpoints](../../../../ats-strategies-backtests/2026-11-24-replication/indicators/R2_BFC/analysis/scores.json).

The chart capture script crops out the label line. I compared every table and banner with the corresponding image and read the footer counts independently. Three OCR values needed correction. March 31 and August 31 also needed their banner separators restored to pipes. [Screenshots](../../../../ats-strategies-backtests/2026-11-24-replication/_data/indicators819/bfc_screens), [OCR](../../../../ats-strategies-backtests/2026-11-24-replication/_data/indicators819/bfc_screens_ocr.json).

| Date | Tick size | OCR | Screenshot |
| --- | ---: | ---: | ---: |
| 2026-01-30 | 1000 | +0.972 | +0.070 |
| 2026-11-04 | 100 | −0.164 | −0.104 |
| 2026-11-11 | 200 | −0.841 | −0.041 |

## Regimes, banner and footer

- **Weak / Flat** uses `abs(score) < 0.03` in the candidate. The remaining rows follow the sign. The selected fixed reading is three units of the reciprocal of the default lookback, with three mean-reversion scales shown below the crossover in the post's first illustration and a panel lookback of 100. The post gives no numeric deadband. On November 6 the unrounded +0.029222170 (50 tick) is weak and −0.030298725 (100 tick) is Mean Rev. Strict and inclusive boundaries on raw scores and strict classification after rounding all match here. Behavior at exactly 0.03 and at other lookbacks remains open. [Author's first figure](../../../content/ats-research/2026-03-18-the-bar-frequency-curve/images/eb4c1de9-e966-4204-9c0b-d7f7bcd494b8_1714x849.png), [November 6 capture](../../../../ats-strategies-backtests/2026-11-24-replication/_data/indicators819/bfc_screens/bfc_11062026.png).
- **Crossover** marks the first Momentum row in a run that reaches the last scale, has at least two Momentum rows, and starts immediately after a Mean Rev row. The ordinary classification is still counted as Momentum. The captures mark 1k tick on November 2 and 4, and 750 tick on November 13. A rule that additionally requires a Mean Rev majority among the lower scales scores equally well. The class uses the simpler rule. [November 2](../../../../ats-strategies-backtests/2026-11-24-replication/_data/indicators819/bfc_screens/bfc_11022026.png), [November 4](../../../../ats-strategies-backtests/2026-11-24-replication/_data/indicators819/bfc_screens/bfc_11042026.png), [November 13](../../../../ats-strategies-backtests/2026-11-24-replication/_data/indicators819/bfc_screens/bfc_11132026.png).
- **Banner** gives priority to `CROSSOVER AT <scale> | mean rev below, momentum above`. Otherwise a strict directional majority gives `MOMENTUM DOMINATES` or `MEAN REVERSION DOMINATES` with the count out of eight. All remaining patterns in the sample use `MIXED - PROCEED WITH CAUTION | MR:n MOM:n WEAK:n`. A weak-majority banner remains untested because the largest weak count is four. [Banner reading scores](../../../../ats-strategies-backtests/2026-11-24-replication/indicators/R2_BFC/analysis/scores.json).
- **Footer** reads `chart: 50 tick | lookback: 100 | MR:n MOM:n weak:n` on all 24 captures. The candidate uses the first configured tick size for this field. The earlier audit shows 1500 tick and remains one chart-field discrepancy outside these 24 dates. The cause of the earlier value and the keyed behavior on other chart settings remain open. [Earlier audit image](../../../../ats-strategies-backtests/2026-11-17/key_check_screenshots/bar_frequency_curve_with_key.png).

## Reproduce the comparison

Run the standard-library analysis from this directory. It writes `RESULT.json` and `analysis/scores.json`, including exact counts, mean and maximum absolute errors versus the displayed values, the raw selected scores and both candidate endpoint timestamps. [Reference](analysis/bfc_reference.py), [fixed readings](analysis/READINGS.md).

```bash
python3 -B analysis/bfc_reference.py
```

The C# 7.3 class has the panel defaults and an empty plot list. On NT8, add the file as an Indicator and keep `Calculate.OnBarClose` for these captures. `CsvLogPath` is optional. An empty path disables logging. A new path per chart produces a CSV with G17 scores, the actual displayed strings, and the selected tick timestamps. Use the `historical_end` row to compare the rendered chart. A `primary` log row reflects whichever secondary close callbacks had arrived at that event. Multiple logs can be passed to the comparator. Its summary gives the native coverage supplied on that run.

```bash
python3 -B analysis/bfc_reference.py --native-csv path/to/bfc-2026-11-02.csv path/to/bfc-2026-11-24.csv
```

Native rendering, timestamp ties, live updates, and nondefault period registration remain unverified. The layout is the independent Round 1 design updated with the observed table, banner, footer, and crossover highlight.

Offline checks reproduced all 192 values with the class's two-pass arithmetic and exercised insufficient history, constant returns, and perfect positive and negative correlation. Synthetic CSVs verified multi-file comparison, crossover text quoting, and detection of a changed display value.

## Agreement by date

| Date | Scores | Regimes | Banner | Footer | MR / MOM / weak |
| --- | ---: | ---: | --- | --- | --- |
| 2025-12-31 | 8/8 | 8/8 | Match | Match | 2 / 4 / 2 |
| 2026-01-30 | 8/8 | 8/8 | Match | Match | 1 / 3 / 4 |
| 2026-02-27 | 8/8 | 8/8 | Match | Match | 3 / 3 / 2 |
| 2026-03-31 | 8/8 | 8/8 | Match | Match | 6 / 0 / 2 |
| 2026-04-30 | 8/8 | 8/8 | Match | Match | 5 / 1 / 2 |
| 2026-05-29 | 8/8 | 8/8 | Match | Match | 6 / 0 / 2 |
| 2026-06-30 | 8/8 | 8/8 | Match | Match | 8 / 0 / 0 |
| 2026-07-31 | 8/8 | 8/8 | Match | Match | 3 / 2 / 3 |
| 2026-08-31 | 8/8 | 8/8 | Match | Match | 3 / 2 / 3 |
| 2026-09-30 | 8/8 | 8/8 | Match | Match | 7 / 0 / 1 |
| 2026-10-30 | 8/8 | 8/8 | Match | Match | 3 / 3 / 2 |
| 2026-11-02 | 8/8 | 8/8 | Match | Match | 6 / 2 / 0 |
| 2026-11-03 | 8/8 | 8/8 | Match | Match | 3 / 3 / 2 |
| 2026-11-04 | 8/8 | 8/8 | Match | Match | 5 / 2 / 1 |
| 2026-11-05 | 8/8 | 8/8 | Match | Match | 4 / 2 / 2 |
| 2026-11-06 | 8/8 | 8/8 | Match | Match | 6 / 1 / 1 |
| 2026-11-09 | 8/8 | 8/8 | Match | Match | 3 / 3 / 2 |
| 2026-11-10 | 8/8 | 8/8 | Match | Match | 2 / 3 / 3 |
| 2026-11-11 | 8/8 | 8/8 | Match | Match | 6 / 0 / 2 |
| 2026-11-12 | 8/8 | 8/8 | Match | Match | 3 / 4 / 1 |
| 2026-11-13 | 8/8 | 8/8 | Match | Match | 4 / 4 / 0 |
| 2026-11-17 | 8/8 | 8/8 | Match | Match | 1 / 5 / 2 |
| 2026-11-20 | 8/8 | 8/8 | Match | Match | 2 / 5 / 1 |
| 2026-11-24 | 8/8 | 8/8 | Match | Match | 2 / 2 / 4 |

## All fixed readings

Each score cell below is the number of matching three-decimal values out of 192. The full log includes coverage and both absolute error metrics for each combination. The two cutoffs within each before/inclusive pair select the same endpoints on this sample. [Definitions](analysis/READINGS.md), [machine-readable score log](../../../../ats-strategies-backtests/2026-11-24-replication/indicators/R2_BFC/analysis/scores.json).

| Returns | Window | Estimator | End before | End inclusive | End previous | Prior primary before | Prior primary inclusive | Terminal excluded |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| delta | L-1 | pearson | 8 | 8 | 19 | 5 | 5 | 20 |
| delta | L-1 | acf | 12 | 12 | 24 | 8 | 8 | 25 |
| delta | L-1 | adjusted-acf | 7 | 7 | 10 | 5 | 5 | 12 |
| delta | L-1 | cosine | 7 | 7 | 8 | 5 | 5 | 10 |
| delta | L | pearson | 11 | 11 | 26 | 15 | 15 | 26 |
| delta | L | acf | 16 | 16 | 27 | 14 | 14 | 27 |
| delta | L | adjusted-acf | 10 | 10 | 21 | 11 | 11 | 21 |
| delta | L | cosine | 4 | 4 | 11 | 6 | 6 | 12 |
| delta | L+1 | pearson | 23 | 23 | 184 | 26 | 26 | 192 |
| delta | L+1 | acf | 20 | 20 | 96 | 21 | 21 | 102 |
| delta | L+1 | adjusted-acf | 21 | 21 | 107 | 21 | 21 | 114 |
| delta | L+1 | cosine | 9 | 9 | 38 | 10 | 10 | 41 |
| simple | L-1 | pearson | 6 | 6 | 18 | 8 | 8 | 19 |
| simple | L-1 | acf | 11 | 11 | 20 | 8 | 8 | 21 |
| simple | L-1 | adjusted-acf | 4 | 4 | 8 | 3 | 3 | 8 |
| simple | L-1 | cosine | 5 | 5 | 8 | 6 | 6 | 9 |
| simple | L | pearson | 13 | 13 | 23 | 15 | 15 | 24 |
| simple | L | acf | 14 | 14 | 27 | 16 | 16 | 28 |
| simple | L | adjusted-acf | 11 | 11 | 22 | 14 | 14 | 23 |
| simple | L | cosine | 5 | 5 | 11 | 9 | 9 | 13 |
| simple | L+1 | pearson | 19 | 19 | 155 | 25 | 25 | 161 |
| simple | L+1 | acf | 16 | 16 | 91 | 18 | 18 | 96 |
| simple | L+1 | adjusted-acf | 18 | 18 | 98 | 17 | 17 | 103 |
| simple | L+1 | cosine | 8 | 8 | 33 | 8 | 8 | 35 |
| log | L-1 | pearson | 6 | 6 | 19 | 8 | 8 | 20 |
| log | L-1 | acf | 12 | 12 | 20 | 7 | 7 | 21 |
| log | L-1 | adjusted-acf | 5 | 5 | 8 | 3 | 3 | 8 |
| log | L-1 | cosine | 6 | 6 | 8 | 6 | 6 | 10 |
| log | L | pearson | 12 | 12 | 23 | 15 | 15 | 24 |
| log | L | acf | 13 | 13 | 27 | 16 | 16 | 28 |
| log | L | adjusted-acf | 10 | 10 | 20 | 13 | 13 | 21 |
| log | L | cosine | 6 | 6 | 11 | 9 | 9 | 13 |
| log | L+1 | pearson | 19 | 19 | 162 | 25 | 25 | 168 |
| log | L+1 | acf | 16 | 16 | 89 | 20 | 20 | 94 |
| log | L+1 | adjusted-acf | 19 | 19 | 100 | 16 | 16 | 105 |
| log | L+1 | cosine | 8 | 8 | 34 | 9 | 9 | 36 |
| body | L-1 | pearson | 7 | 7 | 4 | 1 | 1 | 4 |
| body | L-1 | acf | 4 | 4 | 5 | 2 | 2 | 5 |
| body | L-1 | adjusted-acf | 5 | 5 | 3 | 2 | 2 | 3 |
| body | L-1 | cosine | 3 | 3 | 2 | 1 | 1 | 2 |
| body | L | pearson | 5 | 5 | 6 | 5 | 5 | 6 |
| body | L | acf | 2 | 2 | 6 | 4 | 4 | 6 |
| body | L | adjusted-acf | 4 | 4 | 5 | 3 | 3 | 6 |
| body | L | cosine | 2 | 2 | 4 | 2 | 2 | 5 |
| body | L+1 | pearson | 4 | 4 | 8 | 2 | 2 | 9 |
| body | L+1 | acf | 3 | 3 | 8 | 4 | 4 | 9 |
| body | L+1 | adjusted-acf | 5 | 5 | 7 | 2 | 2 | 8 |
| body | L+1 | cosine | 3 | 3 | 6 | 3 | 3 | 6 |

The display readings use the selected numeric vector. The chart-field score also includes the earlier audit as a separate column.

| Reading | Rows | Banner | Footer count fields | Round 2 chart field | Earlier audit chart field |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| `W0/raw-strict` | 148/192 |  |  |  |  |
| `W0/raw-inclusive` | 148/192 |  |  |  |  |
| `W0/display-strict` | 148/192 |  |  |  |  |
| `W1/raw-strict` | 163/192 |  |  |  |  |
| `W1/raw-inclusive` | 163/192 |  |  |  |  |
| `W1/display-strict` | 162/192 |  |  |  |  |
| `W2/raw-strict` | 179/192 |  |  |  |  |
| `W2/raw-inclusive` | 179/192 |  |  |  |  |
| `W2/display-strict` | 177/192 |  |  |  |  |
| `W3/raw-strict` | 192/192 |  |  |  |  |
| `W3/raw-inclusive` | 192/192 |  |  |  |  |
| `W3/display-strict` | 192/192 |  |  |  |  |
| `W4/raw-strict` | 175/192 |  |  |  |  |
| `W4/raw-inclusive` | 175/192 |  |  |  |  |
| `W4/display-strict` | 175/192 |  |  |  |  |
| `X0` | 189/192 | 21/24 |  |  |  |
| `X1` | 191/192 | 23/24 |  |  |  |
| `X2` | 190/192 | 22/24 |  |  |  |
| `X3` | 189/192 | 21/24 |  |  |  |
| `X4` | 192/192 | 24/24 |  |  |  |
| `X5` | 192/192 | 24/24 |  |  |  |
| `X6` | 190/192 | 22/24 |  |  |  |
| `X7` | 191/192 | 23/24 |  |  |  |
| `X8` | 188/192 | 22/24 |  |  |  |
| `count/ordinary` |  |  | 72/72 |  |  |
| `count/weak` |  |  | 66/72 |  |  |
| `count/omit` |  |  | 69/72 |  |  |
| `banner/majority/crossover-first` |  | 24/24 |  |  |  |
| `banner/majority/dominance-first` |  | 22/24 |  |  |  |
| `banner/plurality/crossover-first` |  | 21/24 |  |  |  |
| `banner/plurality/dominance-first` |  | 19/24 |  |  |  |
| `banner/weak-majority/crossover-first` |  | 24/24 |  |  |  |
| `banner/weak-majority/dominance-first` |  | 22/24 |  |  |  |
| `banner/oscillating-mixed/crossover-first` |  | 20/24 |  |  |  |
| `banner/oscillating-mixed/dominance-first` |  | 17/24 |  |  |  |
| `chart/primary` |  |  |  | 0/24 | Differs |
| `chart/first` |  |  |  | 24/24 | Differs |
| `chart/last` |  |  |  | 0/24 | Match |
