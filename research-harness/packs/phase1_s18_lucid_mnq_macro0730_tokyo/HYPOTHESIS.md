# Slot 108 | MNQ pre-open continuation on synchronized LucidPro accounts

**Hypothesis.** New liquidity at the Asian open and staggered repricing after 07:30 CT may extend a volume-confirmed price move. Passive liquidity providers fading the first imbalance and hedgers transferring inventory supply the other side. Gains before the US cash open could accelerate the first payout on the synchronized fleet. Reversal, exhausted news, sparse books and increased cost per dollar of risk can instead erode the cushion. The experiment tests incremental bank-settled owner cash after tax. Keeping v48 evaluations unchanged isolates funded trading.

## Evidence used before implementation

Local immutable academic.db, via query_papers_ro.py research-brief (10) on equity-index futures overnight Tokyo opening range and macro announcements, query (8) on intraday momentum, opening breakouts and news, and targeted FTS searches. Page numbers refer to retrieved text chunks. These are analogies, with no empirical claim about this MNQ fleet.

* Boyarchenko, Larsen & Whelan (2022), *The Overnight Drift*, file `403276`, p. 6, “return predictability around Tokyo open shifts forward by one hour”, pp. 18–19, “price reversals are strongest at the opening of Asian (19:00 and 20:00) and European markets”. The fixed Chicago window aligns with the Tokyo open in Chicago daylight time and lags it an hour in winter. Reversal evidence argues against buying the initial move blindly. Wait for the completed range and require participation. Weak winter results would undermine a Tokyo interpretation.
* Andersen, Bondarenko, Kyle & Obizhaeva (2018), *Intraday Trading Invariance in the E-mini S&P 500 Futures Market*, file `beb0a0`, pp. 34–35, “the 7:30 spike is obviously more pronounced for volume, number of trades, and volatility.” Use a trailing six-minute volume comparison. No full-day ranking or announcement calendar.
* Kurov, Sancetta, Strasser & Wolfe (2017), *Price Drift Before U.S. Macroeconomic News: Private Information About Public Announcements?*, file `d85676`, pp. 14–15, “we find some evidence of ongoing price adjustment after the first minute.” Require directional persistence through six complete minutes. The drift might already be spent.
* Zarattini, Aziz & Barbon (2025), *Beat the Market: An Effective Intraday Momentum Strategy for S&P 500 ETF (SPY)*, file `865010`, pp. 2–3, “an annualized return of 19.6%, and a Sharpe Ratio of 1.33”, pp. 8–9, “going long if the price is above the Noise Area and short if it is below.” Their historical result motivates trading outside a range with limited entry frequency. It supplies no synthetic return parameter.
* Goldberg & Mahmoud (2016), *Drawdown: From Practice to Theory and Back Again*, file `0f4709`, p. 1, “An important feature of CED is its sensitivity to serial correlation.” Retain clustered volatility and both 21- and 63-session blocks. Inspect tail outlay separately from average cash.

## Locked two-switch design

| Macro enabled | Tokyo off | Tokyo on |
|---|---|---|
| No | policy_only | tokyo |
| Yes | macro | combo |

Switches only add events. All arms keep VORB and VBreak2. Policy-only emits zero generic events. Mode is composite with incumbent_v48 evaluation. One-based m is the bar close after 17:00 Chicago. The bridge enters on the following open.

* Tokyo uses the 19:00–19:15 range (m121–135). Take the first m136–180 close at least one tick outside, in the breakout direction, with volume at least the range average. Exit by 23:30 (390).
* Macro uses O871 to C876 (07:30–07:36). Sign the move if at least 40 ticks, at least 60% of the six-bar range, and six-bar volume at least 1.5 times the preceding six minutes. Exit by 08:25 (925).
* Each stop is the corresponding full reference range rounded to ticks and clipped to 48–200 ticks. Target is twice the stop. At most two events per full session. Reject malformed or missing signal bars, nonpositive volume, shortened sessions and unavailable scheduled windows. Timed exits precede the earliest incumbent decision. The bridge owns stops, gaps, cost and sizing. A gap can exceed nominal risk.

## Risk and falsification

Five LucidPro 50K DLL_OFF slots, MNQ only. All four arms use canary off, stagger 0, cooldown 126, stop after 3 failed groups, daily caps $1,500/$950, risk fractions .075/.125, request threshold $2,000 and reserves [2000,2000,2000,2000,0]. Opening wallet $5,000. Stock v48/v9 and no_trade stay unchanged. Family mnq_incumbent. Friction v4, horizon 252, stride 21, B=6000, s=13, alpha=0.0005494505494505495. Bridge thresholds are $500 minimum improvement, 0.05 absolute ruin ceiling, $5,000 absolute tail-outlay limit and $2,500 relative outlay budget. The synthetic promotion check additionally requires exactly zero observed candidate ruin.

A sleeve must improve on stock, zero and policy_only in base and half_edge. A negative incremental result in either era falsifies that history's economic case. Report simultaneous two-era bridge screen power with both blocks, all five required stresses, adjacency, target-first stability and multiplicity correction. Diagnose measured_1 separately. Count any passing sleeve in SleeveNull as a false admission. Poor reproducibility or inability to resolve the corrected tail warrants holding the study. Synthetic results alone do not establish a real-feed CHANGE.
