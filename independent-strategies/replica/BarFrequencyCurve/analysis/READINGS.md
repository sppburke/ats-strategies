# Fixed readings

## First pass

The post describes direct serial correlation of returns. Every numeric reading uses lag one, and the chart panel supplies the lookback of 100 and the tick sizes. The following Cartesian product is scored in full.

- Returns `delta` (close minus previous close), `simple` (close divided by previous close minus one), `log` (log of that ratio), and `body` (close minus open).
- Window `L-1` returns (100 closes for close-to-close), `L` returns (Round 1), and `L+1` returns (100 adjacent pairs). For candle bodies, a return consumes one bar.
- Estimator `pearson` (separately centered lag vectors), `acf` (common full-window mean and full-window sum of squares), `adjusted-acf` (same with covariance and variance averaged separately), and `cosine` (uncentered paired dot product divided by the product of the paired Euclidean norms).
- Alignment `end-before` and `end-inclusive` apply the template's last five-minute close, 16:00 CT, and select the last tick bar strictly before or at-or-before it. `end-previous` backs up one secondary bar from `end-before` to test a terminal tick bar that never delivered a close event. `prior-primary-before` and `prior-primary-inclusive` use the preceding primary close at 15:55 CT to test one primary event of staleness.

No offset or return window is estimated from the numeric targets. The five alignments intentionally score ties and duplicate endpoints. For the last day in the export, the dump coverage is assessed separately.

## Session truncation

`terminal-excluded` tests the same score formulas with the last completed secondary bar available when loading history through that date. For a session present inside the long OnBarClose export, the next session delivers the prior session's otherwise terminal bar. Identify this row by the common last trade timestamp at all eight scales followed by the next session in each file. Retain the penultimate row in that case. When the export already ends on the capture date, retain the last exported row. This convention uses timestamps and export completeness, with no price or target-based switch. Score it against all four return types, three windows, and four estimators from the first pass.

## Display

The post's first figure shows one crossover scale, three mean-reversion scales, and four momentum scales. The post describes two directional regimes and three ordinary table labels. As fixed deadband readings, test zero and the reciprocal of the panel's default lookback multiplied by each of those source counts (one, two, three, four). Test each on raw scores with strict or inclusive weak boundaries, and on the three-decimal display with a strict boundary. These are interpretations of the source, which provides no numerical deadband. The default-panel calculation and a reciprocal of the current lookback coincide here.

Apply crossover candidates to the leading raw scores and the ordinary labels. Retain the ordinary classifications for counts unless the reading explicitly reclassifies the highlighted row. In the table below, an upward crossing is marked on its momentum-side endpoint unless otherwise specified.

| ID | Crossover reading |
| --- | --- |
| X0 | No crossover. |
| X1 | A clean raw sign partition, with negative values preceding positive values. |
| X2 | A clean partition after ignoring weak rows. |
| X3 | A negative-to-positive step, followed only by positive scores, with at least one continuation point. Use raw signs. |
| X4 | A Mean Rev-to-Momentum step, followed only by Momentum labels, with at least one continuation point. |
| X5 | X4 and a strict majority of Mean Rev on the lower side. |
| X6 | The first adjacent Mean Rev-to-Momentum transition with both runs confirmed by one neighboring row on their own side. |
| X7 | A Mean Rev-to-Momentum step with a strict majority of Mean Rev below and a strict majority of Momentum at or above it, including at least one point above it. |
| X8 | X4 with the highlighted row changed to the closer endpoint to zero. |

Use the X4 display to score whether a crossover counts with its ordinary regime, counts as weak or is omitted. Score crossover-first and dominance-first banners. Each dominance reading tests a strict majority of all eight, a unique directional plurality, a strict majority with a weak-majority banner, or a strict majority overridden by multiple raw zero crossings. Mixed banners include the three ordinary counts. Score chart field readings reporting the primary bars period, first configured tick size, or last configured tick size across 24 new captures and the earlier audit footer.
