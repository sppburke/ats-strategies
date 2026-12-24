# MES opening-range trend on MyFundedFutures Rapid EOD $50K

Phase 3, slot 3. Written before any run on real bars. No market data was seen while designing it.

| | |
|---|---|
| Family and mechanism | `mes_open_trend_mffu`, `mes_open_range_vol_scaled_breakout_cash_close_hold_v1` |
| Study number and threshold | `s = 1`, `alpha_1 = 0.05` |
| Instrument and wrapper | MES standalone, three uncapped funded slots (`fDayCap=0`), at most 30 micros, flat by 15:05 CT |
| Baseline | `no_trade` |
| Evidence status | `PROVISIONAL_PARTIAL_CONFIRMATION` and `PROVISIONAL_INCOMPLETE_NEWS`. Neither allows an actionable `CHANGE` |

**Expected outcome: `KEEP`.** The published effect is small, there is recent evidence against it, and the study has little power at that size ([Power](#power)).

## Mechanism

**The claim.** When MES closes clearly beyond its first 30 minutes of trading, the move tends to continue to the 15:00 CT cash close.

**Who pays.** Traders who must trade in the direction of the day's move whatever the price: option dealers who are short gamma, leveraged ETFs that rebalance near the close, and institutions that spread one decision over the day. Liquidity providers who fade the breakout also pay on trend days. The flows are recurring obligations, which is why the effect could persist.

**Why no target.** Most breakouts fail. The payoff has to come from the few days that trend to the close, and funded payouts here are uncapped, so a target would remove exactly the trades that pay.

## Evidence

Found with `scripts/query_papers_ro.py`. File names are those in the local library.

| For | Finding |
|---|---|
| Zarattini, Aziz and Barbon (2025), `2025_Beat-the-Market...865010` | SPY breakouts held to the close, 2007 to early 2024: Sharpe 0.61 with a wide stop and $0.10 a share per trade after costs. By my conversion that is about 4 bp, or roughly 2 MES points |
| Zarattini and Pagani (2026), `2026_Improving-Performance-with-Fast-Alphas...4904a8` | SPY breakouts from ATR bands around the open, flat at the close, 2007 to January 2026: Sharpe about 0.87 net of fees |
| Baltussen, Da, Lammers and Martens (2021), `2021_Hedging-Demand...623ba8` | In over 60 futures, the return so far that day predicts the last half hour. Stronger when dealers are short gamma |
| Gao, Han, Li and Zhou (2018), `2018_Market-Intraday-Momentum__37d4d1` | SPY's first half hour predicts its last. Stronger on volatile days |
| Zarattini, Barbon and Aziz (2024), `2024_A-Profitable-Day-Trading-Strategy...942301` | Reviews opening-range studies: no profit target and an added stop both helped in Taiwan futures (Wu et al. 2020), and profits grew with volatility in crude oil and S&P 500 futures (Lundström 2017) |

| Against | Finding |
|---|---|
| Adams et al. (2026), `2026_Do-S-P-500-Options-Increase-Market-Volatility...6b256a` | In E-mini futures from 2018 to 2024, two-hour momentum was **-2.2 bp** in the quarter of intervals with the most dealer gamma. A related paper cites them for dealers being long gamma in 88% of intervals (`2026_Intraday-0DTE...b140ae`). This is the main reason the edge may be gone, above all in the 2024-2026 era |
| McLean and Pontiff (2016), cited in `2026_The-False-Discovery-Rate-in-Finance...d82808` | Published predictors lost about 58% of their return after publication |
| Zarattini, Barbon and Aziz (2024) | A 5-minute range beat a 30-minute one for stocks. This study uses 30 minutes because MES costs weigh more on small early moves |

## The rule

One decision per session, made on a bar's close and filled at the next open.

1. **Opening range:** the high and low of the 30 bars closing 08:31 to 09:00 CT (`m` 931 to 960).
2. **Volatility scale:** the median cash-session range of the previous 20 sessions (`signals.compute_yardstick`).
3. **Entry:** the first close beyond the range by `buffer_frac` × scale, up or down, decided by 12:00 CT (`m` 1140).
4. **Stop:** `stop_frac` × scale from the fill, in whole ticks, never under 16 ticks (4 points).
5. **Exit:** the 15:00 CT close (`m` 1320). No target.
6. **No trade** on early closes, before ten sessions of history, or when an opening-range bar is missing.

Every level is a difference between whole-tick prices, so adding a constant to the back-adjusted feed changes nothing.

### Parameters

| Parameter | Values | Expected effect of a higher value |
|---|---|---|
| `buffer_frac` | 0.05, 0.15 | Fewer trades, each later and after a stronger move |
| `stop_frac` | 0.25, 0.40 | Fewer stop-outs, a larger loss on each, and fewer contracts |

That makes four arms: `b05_s25`, `b05_s40`, `b15_s25`, `b15_s40`. The range length, entry cutoff, exit, 16-tick floor and lack of a target are fixed and are part of the reservation digest. They were chosen on judgment and from the literature, not from a test.

### What the contract changes

- **Evaluation winners are capped by the firm's rules, not by this strategy.** Because no day may exceed 30% of the total profit, the harness aims for $875 a day, about 1.8 times what a new evaluation risks per trade. Only funded accounts hold uncapped.
- **The first payout is far away.** It needs $4,100 of profit: a $2,100 buffer, a $1,500 reserve and the $500 minimum. That is about 27 times the $150 a new funded account aims to risk per trade.
- **News:** funded entries stop six minutes before each covered release and positions close five minutes before. CPI and payrolls come out at 07:30 CT, before the first possible entry, so only FOMC days matter. The calendar has them from January 2026. Before that, the backtest holds through about 16 FOMC releases a year that the live rules would forbid.

## Stakes

| | Value | Why |
|---|---|---|
| `delta_min` | $900 a year after tax | $300 per slot, as in the first round of Phase 1 ($1,500 for five) |
| `max_ruin_prob` | 0.05 | The launcher's default, half the limit used in that round |
| `max_outlay` | $4,500 | The limit every Phase 1 study used, out of a $5,000 opening wallet |

`B = 2000`, 21- and 63-session blocks, 252-session horizon, 20 warm-up sessions. Required minutes: 931, 960 and 1320.

## Falsifier

Drop the idea on this contract if the lead arm returns `KEEP`: in either era the 90% interval ends below $900, a cost stress loses money, or ruin or outlay is over its limit. Don't change the grid and try again. A rerun, or the same idea on another instrument, is `s = 2` in this family.

If it isn't `KEEP`, treat these as warnings that the mechanism is wrong even so:

- The gain comes from 2020-2023 and is absent in 2024-2026, as the dealer-gamma evidence predicts.
- The wider stop is worse in both eras, so trades that survive don't trend.

## Already seen

This idea is not fresh, even though the family is.

- MNQ, which moves closely with MES, already has an opening-range breakout: `VORB`, half of the incumbent. 76,800 rule variants of the two incumbent sleeves have been tried.
- Phase 1 study `s = 9`, `mnq_open_noise_band_trend_vol_scaled_hold_v1`, tested an opening-band trend with a volatility-scaled hold on MNQ. It was negative standalone and returned `KEEP`.
- Earlier work used the whole 18-future archive, MES included, through 2026-12-08.

The assignment sets a new family at `s = 1`. The playbook counts another instrument as another study of the same idea. Counted that way this would be `s = 13` in `mnq_incumbent`, with `alpha = 0.00055`. **Report the adjusted p-values against both thresholds.** `B = 2000` is enough to resolve the stricter one.

## Power

Six assumed edges, each run through the harness's own pricing, accounts, bootstrap and verdict on synthetic 2020-2026
histories (`synthetic_power.py`, results in `reports/synthetic_power.json`). The volatility levels come from public VIX
and index averages. Cash is after tax, for the best of the four arms chosen in hindsight, so it flatters the strategy.

| True edge | Gross points per trade | Cash per year | Weaker era | Histories that pass every gate |
|---|---:|---:|---:|---:|
| No edge | 0.2 | -$2,100 | -$2,400 | 0 of 13 |
| Half the published effect, as after typical decay | 1.1 | -$1,600 | -$1,900 | 0 of 13 |
| The published effect | 2.2 | -$100 | -$700 | 0 of 14 |
| Twice | 4.6 | +$8,800 | +$6,700 | 0 of 19 |
| Nearly three times | 6.2 | +$19,300 | +$17,200 | 1 of 10 |
| Three and a half times | 7.8 | +$36,800 | +$33,600 | 5 of 6 |

- **The published effect only breaks even here.** Evaluation fees, tax and the distant first payout absorb it.
- **A pass needs about three times the published effect or more.** Payouts come from a few good years, so four years of data
  per era can't separate even +$8,800 a year from zero.
- **`KEEP` would not show that MES has stopped trending.** It would show that this contract can't turn the trend into
  reliable cash. At the published effect, the outlay limit alone fails 9 of 14 histories.

The counts are small, so read the last column as "none", "rarely" and "usually". To run faster, these histories use 5-minute
bars after the opening range and 100 resamples instead of 2,000.

## Limits

- The unadjusted MES feed confirms only 2025-05-21 to 2026-07-31. Nothing confirms 2020-2023.
- Slippage is assumed at one and two ticks a side. There are no live MES fills to check it against.
- No production version exists, so parity gates A and B are blocked. The holdout stays sealed, with no looks authorized.
- The report includes the mandatory check against MNQ incumbent trades by date. High overlap would mean this adds little to what already runs.
