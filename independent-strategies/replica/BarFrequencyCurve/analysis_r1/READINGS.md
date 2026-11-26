# Fixed readings for round 1

Each estimator acts independently on the closed bars of one tick size. The post describes serial correlation in returns, so use one bar of lag for all first-pass readings. `L` is the panel's lookback. Return-level alternatives come from the difference between measuring price changes, proportional returns, or candle direction. Normalization and sample boundaries are separate plausible readings of “autocorrelation” and “lookback”.

| ID | Score reading |
| --- | --- |
| S1 | Pearson correlation of successive close-to-close changes, using `L` changes from `L+1` closes. |
| S2 | Same changes and lag. Center all `L` changes on their common mean, sum the products of successive centered changes, and divide by the sum of all `L` centered squares. |
| S3 | S1 with simple proportional returns `C[t] / C[t-1] - 1`. |
| S4 | S1 with log returns `log(C_t / C_{t-1})`. |
| S5 | Pearson correlation of successive candle bodies `C[t] - O[t]`, using `L` bars. |
| S6 | S1 with `L` closes, giving `L-1` changes. |
| S7 | S1 without centering either vector. Divide the dot product by the product of the two vector norms. |

For each reading, compare the latest completed tick bar strictly before a primary close (A1) or at or before it (A2). They differ only on an equal timestamp. A3, an update with an in-flight bar or different event ordering, requires event-level replay observations. Zero-variance Pearson or ACF is undefined in this draft. Estimators are compared at fixed anchors against all eight numeric targets. Without time-aligned bars, their fidelity is unavailable.

| ID | Regime reading applied to the eight signed scores |
| --- | --- |
| R1 | Sign alone, with only exact zero Weak / Flat. |
| R2 | Sign, with exact zeros weak and scores tied for nearest zero also Weak / Flat when both signs occur. This reads the article's highlighted crossover scale as a relative measure of proximity to zero. |
| R3 | Same relative proximity as R2, with the highlighted nonzero row labeled CROSSOVER. Count it with the weak group. |
| R4 | A symmetric weak band of one reciprocal lookback, inclusive. This is a window-derived hypothesis with no independent cutoff parameter. |
| R5 | Apply R2 on general curves. On a fully populated curve with all negative scores preceding all positive scores, the clean upward crossover shown in the post labels intervening zero rows CROSSOVER, or, for adjacent opposite signs, labels the nearer of those two rows CROSSOVER (both on a tie). Use sign elsewhere and count CROSSOVER with the weak group. |

Count the three labels (grouping CROSSOVER with weak in R3 and R5). Score exact row labels and count fields independently. Use the displayed values as decimal measurements, and check whether their rounding uncertainty could change the result.

| ID | Banner reading |
| --- | --- |
| B1 | A group dominates when it holds a strict majority of all eight scales. Otherwise show a mixed banner. |
| B2 | A group dominates when its count strictly exceeds both other counts. Otherwise show a mixed banner. |
| B3 | A curve with multiple sign crossings shows a mixed banner. Otherwise apply B1. This tests using the article's oscillating shape as a banner override. |

Score the banner readings using the observed row counts, and for B3 also the observed score signs. Compare the caption and numerator/denominator as one result.

| ID | Footer chart field reading |
| --- | --- |
| F1 | Use the primary chart's configured bars period. |
| F2 | Use the final displayed tick size. It could be a constant or an artifact of which series supplied the render context. |

Compare the literal footer chart field. This tests what it reports on a 5-minute primary.
