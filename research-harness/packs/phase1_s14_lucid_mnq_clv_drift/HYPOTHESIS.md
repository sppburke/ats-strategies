# Opening direction and accumulated one-minute close location

**Claim to falsify.** When the first half-hour and the last 30 closes agree on direction, repeated closes near one end of the range may reflect persistent index hedging or order splitting. A timed continuation trade could increase the frequency of banked payouts from the synchronized LucidPro $50K DLL_OFF five-slot MNQ fleet. The crucial comparison is the same fleet with no CLV orders. A policy gain alone provides no evidence for this signal.

## Evidence behind the design

I searched the read-only academic library with the research brief on index-futures price formation, closing pressure and liquidity reversal, then queried intraday momentum profitability, transaction costs, reversal and drawdown-constrained Kelly. Page numbers below refer to the indexed PDF extracts.

* Joel Hasbrouck (2000), *Intraday Price Formation in US Equity Index Markets*, file **68f7d3**, pp. 2–3, reports “most of the price discovery for both indexes occurs in the E-mini markets”. Use contemporaneous futures bars alone. This evidence predates MNQ and does not establish a CLV premium.
* Lei Gao, Yufeng Han, Sophia Zhengzi Li and Guofu Zhou (2018), *Market Intraday Momentum*, file **37d4d1**, pp. 27–28, find the “market return in the first half-hour predicts the market return in the last half-hour”. The timing strategy on p. 18 has Sharpe 1.08. Require opening direction agreement even when recent CLV is strong. The morning trade and holding beyond the cash close are extrapolations.
* Guido Baltussen, Zhi Da, Sten Lammers and Martin Martens (2021), *Hedging Demand and Market Intraday Momentum*, file **623ba8**, pp. 10–11, report a “positive net Sharpe ratio when we assume transaction cost equal to a tick” in S&P 500 futures. Concentrate exposure in two fixed windows, limit turnover and challenge the result at two and four ticks per leg. CLV is only a proxy for pressure.
* Guido Baltussen, Zhi Da and Amar Soebhag (2025), *End-of-Day Reversal*, file **faa9de**, pp. 18–19, find a positive own-return component but “negative profitability of the XS strategy comes solely from the crosscovariance”. Keep the signal within one index. Closing liquidity replenishment and transitory price pressure could still reverse the trade.
* Enzo Busseti, Ernest K. Ryu and Stephen Boyd (2016), *Risk-Constrained Kelly Gambling*, file **6bae06**, pp. 6–7, explicitly constrain the “probability of a drop in wealth”. Treat ruin and owner outlay as separate constraints. A synchronized loss affects all five accounts. No Kelly leverage estimate is fitted here.

## Frozen rule and bounds

At 10:31 and 14:32 CT (m 1051 and 1292), take the sign of C960 minus O931. Multiply by the equal-weight mean of (2C−H−L)/(H−L) over 30 completed minutes including the decision. Enter that opening direction on the next available open if the product reaches the threshold. Use valid, positive-volume OHLCV with positive ranges in both samples. Skip shortened sessions and unavailable exit windows. Skip the entire morning opportunity on a VORB signal day, even if that position closed early. VORB decisions end before 1051. Morning exits by 1105 (11:25), before VBreak2's first possible 1110 decision. The afternoon sample includes the 1291 VBreak2 flatten callback. Exit by 1360 (15:40), before the 1365 hard limit.

| Monotone arm | Threshold | Orders per day |
|---|---:|---:|
| clv_08 | 0.08 | 0–2 |
| clv_16 | 0.16 | 0–2 |
| policy_only | 1.01 | 0 |

Stop ticks equal ceil(4 × recent mean one-minute range / 0.25), clipped to [2, 320]. Target is twice that distance. Maximum nominal loss per micro before costs or gaps is $160. The bridge controls sizing, evaluation targets, day caps and all fills. Evaluation and funded accounts both use the composite. No competing generic sleeve.

Each arm has canary off, stagger 0, cooldown 126, stop after three failed cohorts, funded caps $1,500 then $950, minimum request $2,000, risk fractions 0.075 then 0.125 and reserves [$2,000 × 4, $0]. Two launches at most within 252 sessions cost $1,561 plus $600 VPS at standard fees. Even list fees imply $2,830 maximum spend against $5,000. Absolute base worst-5% outlay limit and relative budget are $2,500. The bridge requires a positive ruin limit, set to 0.000001. The synthetic admission rule requires exactly 0.0 observed ruin.

**Decision.** Count after-tax bank-settled fleet cash only. Plan s=13, α=0.0005494505494505495, B=6000, horizon 252, stride 21, blocks 21 and 63, friction version 4, $250 minimum gain, with full bridge gates on both development series at Stage 2. A sleeve must also beat unchanged v48/v9, cash zero and policy_only in both eras on base and half_edge. Reject any SleeveNull false admission. Require positive net and nonnegative stock delta on every mandatory stress, stable target-first, neighboring-arm support and adjusted significance versus stock and zero. Never promote an approximate screen as a confirmed result.
