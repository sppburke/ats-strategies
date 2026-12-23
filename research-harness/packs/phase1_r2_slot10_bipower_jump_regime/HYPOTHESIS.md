# Bipower jump-share reversion before the US open (MNQ)

Phase 1, Round 2, Slot 10 (DIFFERENT). Written before any real-bar run of this mechanism. No result of it is known.

| | |
|---|---|
| `MECHANISM_KEY` | `mnq_preus_bipower_jump_share_liquidity_reversion_v1` |
| `STUDY_MODE` | `composite`, next to the unmodified VORB + VBreak2 |
| Account | Five-slot LucidPro $50,000, MNQ only |
| Direction | **Fade jumps. Never trade continuous moves.** |

## Mechanism

Between 02:00 and 08:30 CT the MNQ book is thinner than in US hours. A burst of urgent orders can empty it, and the price jumps further than the information in the orders justifies. Once liquidity providers refill the book, part of the move comes back.

- **Who pays:** traders who need immediacy at that moment, such as stop-outs, margin-driven sellers and sweeps.
- **Who else is on our side:** slower liquidity suppliers who step in after the burst.
- **Why it can persist:** holding inventory through a burst is risky, so the refill is paid for (Grossman and Miller 1988, as used in papers 3 and 7 below).

Bipower variation tells a jump from a trend of the same size. Over the trailing 60 one-minute log returns:

```text
RV = sum(r_i^2)     BV = (pi/2) * sum(|r_i| * |r_{i-1}|)     RJ = max(RV - BV, 0) / max(RV, eps)
```

A smooth 100-point trend has `RJ` near 0. One isolated 100-point minute pushes `RJ` towards 1.

## Why fade, and not follow

The assignment allowed either direction. The literature favours the fade:

| Evidence | Paper |
|---|---|
| E-mini S&P 500, 01:00-15:15 CT, 2010-2017: 67.2% of drift bursts reverse in the next five minutes at a test threshold of 4.0, and 70.8% at 4.5. The slope of the next return on the burst is -0.26, then -0.36. Stronger bursts revert more. | 3 |
| Down bursts average -37.39 bp, then +8.01 bp. Up bursts average +36.41 bp, then -5.44 bp. Both sides revert, so both are traded. | 3 |
| "Jumps" found by bipower variation at low frequency are mostly bursts of volatility, with severe shocks to liquidity behind them. | 2 |
| Most one-minute stock jumps have no news. The authors conjecture vanishing liquidity. | 4 |
| Momentum is 5.94% after continuous information and -2.07% after discrete information (six-month horizon, stocks). Smooth moves persist and jumps don't. | 8 |

**Evidence against it, stated up front:**

- **The published reversal is too optimistic for a live rule.** Paper 3 dates each burst at a local extreme of its statistic, which is known only afterwards. We enter later, so we should capture less.
- **Market-wide bursts are mostly permanent.** In paper 5 (French large caps, down moves only) the transient part is 0.78% against a permanent 1.33%, so about 37% of the peak move comes back. Designated market makers also sell into such events.
- **Many jumps are news.** Paper 1 ties large ones to scheduled releases: a Fed decision for the S&P 500, and an 08:30 ET trade report for the dollar-mark rate.
- The papers cover the S&P 500 and stocks, not MNQ.

## Rules

All times are bar closes. `m` is minutes after 17:00 CT.

| Step | Rule | Source |
|---|---|---|
| Measure | 60 returns, none from before 02:00 CT (`m` = 540). A missing bar blocks the window. | Avoids mixing quiet Asian returns into the estimate |
| Decide | 03:00-07:00 CT (`m` = 600-840) | First full hour, up to 30 minutes before 08:30 ET. Paper 6: prices drift the informed way for about 30 minutes before releases, and that drift is about 40% of the full move |
| Trigger | `RJ >= rj_min`, and the largest return of the hour is 1 to 5 minutes old | Five minutes is the burst window in paper 3 |
| Absorption | First close that doesn't extend the jump | The causal stand-in for the burst peak |
| Room | At least 40 ticks still separate the close from the pre-jump price | Keeps the target above costs |
| Entry | Against the jump, at the next open. One trade per session | |
| Stop | 3 x the hour's mean one-minute true range, at least 40 ticks | |
| Target | `retrace` x the distance back to the pre-jump price | |
| Flat | `min(928, session_end)`, 08:28 CT | VORB can't decide before `m` = 944 |

Nothing in this table is searched except `rj_min` and `retrace`.

## Parameters and expected direction

| Arm | `rj_min` | `retrace` |
|---|---:|---:|
| `rj234_ret050` | 0.234 | 0.5 |
| `rj234_ret100` | 0.234 | 1.0 |
| `rj311_ret050` | 0.311 | 0.5 |
| `rj311_ret100` | 0.311 | 1.0 |

- **`rj_min`** holds the 99% and 99.9% critical values of the ratio statistic in paper 1, eq. (18), for 60 returns under constant volatility: `z * sqrt((pi^2/4 + pi - 5) / 60)`. That paper finds significant jumps on 14.1% and 7.6% of S&P 500 days at those levels, from five-minute returns and skip-one products. This pack uses the adjacent products the assignment specifies. *Higher means fewer trades and more reversal per trade.*
- **`retrace`** aims halfway or all the way back. *Higher means fewer targets hit and larger wins.* Papers 3 and 5 put the average retracement at 15-37%, so the full target is ambitious.

**Funded policy, the same in all four arms:** `f_day_cap_p1 = 0.0`. The sleeve trades before VORB, and a morning win above $300 would otherwise mute the incumbent before Payout 1. It is a fixed guard, not a searched setting. The repeat-payout cap stays at $300.

## Preregistered thresholds

| `delta_min` | `max_ruin_prob` | `max_outlay` |
|---:|---:|---:|
| $1,250 a year | 0.08 | $4,500 |

- **Eras:** 2020-05-26 to 2023-12-31, and 2024-01-01 to 2026-07-31. Each has to pass on its own.
- **Blocks:** 21 and 63 sessions. `B` comes from the host's study number and is at least 1,100 for `s >= 10`.
- **Second feed:** back-adjusted NinjaTrader bars, required.

## Falsifiers

1. Every arm returns `KEEP`: drop the mechanism. No new grid, no long-only rescue.
2. The 0.311 arms earn no more per trade than the 0.234 arms in either era: the jump share carries no information, even if an arm is profitable.
3. The gain exists in one era or on one feed only: not promotable.

## What to expect

This is a hard test, and a negative result is the likely one.

A Monte Carlo with **assumed** dynamics (fat-tailed minutes, an eight-minute half-life, 3.5 points of volatility per minute, two ticks of slippage a side) gave about 73 trades a year at 0.311 and 125 at 0.234:

| Assumed share of the jump that reverts | Net points per trade across the four arms |
|---:|---:|
| 0% | -0.6 to -1.4 |
| 30% | -0.6 to +0.9 |

Standard errors are 0.4 to 0.9 points per arm. So the bracket creates no edge by itself, and a reversal of the published size barely clears costs. Those runs say nothing about real MNQ bars, and no constant was changed because of them.

## Two things a reviewer should know

1. **The gain can't be credited to the sleeve alone.** Every arm also removes the Payout-1 daily cap, so `delta` against the incumbent mixes both effects. Before promoting any arm, compare it with the incumbent under the same cap change.
2. **Earlier results were visible.** The Round 1 summaries (Slot 9's European-open continuation lost, Slot 8's VWAP fade was slightly positive) were read before this was written. The direction rests on the papers, but those results point the same way.

## Why this isn't a closed family

| Closed family | Difference |
|---|---|
| `r173_rejected_mnq_rules`: overnight sweep fades, gap fades, momentum | Those trigger on a price level or a gap. This has no reference level: the trigger is a share of variance, and an equal-sized smooth move is ignored (tested). **It is the nearest relative:** a jump through an overnight high could trigger both. |
| `vorb_vbreak2_inner_micro_tweaks` | The incumbent's signals and exits are untouched. |
| `account_setting_grids` | One fixed cap setting, not a grid. |
| `spd011_passive_breakout_limits` | Market entry after the jump. No resting breakout order. |
| `v1_q2_stuck_relaxation`, `phase1_cross_instrument_es_rty` | Not used. MNQ bars only. |
| Round 1, Slots 5, 6, 8 and 9 | Those use VWAP bands, a lunch range or the European-open impulse. |

## Data and holdout

- **Development data:** the two pinned MNQ files through 2026-07-31. Earlier studies have used them, so any pass is retrospective.
- **Holdout:** `phase1_mnq_databento_20260801_20261028` stays sealed.
- **Costs:** `execution_physics.v1` is `UNCALIBRATED`, with 0 of 30 verified fills.
- **Gates A and B** are blocked: no production version of this sleeve exists.

## Literature

Retrieved from the local 14,214-paper library. Files are under `library/<topic>/`.

| # | Title | Topic | File |
|---:|---|---|---|
| 1 | Roughing It Up: Including Jump Components in the Measurement, Modeling, and Forecasting of Return Volatility (Andersen, Bollerslev, Diebold 2007) | volatility-options-derivatives | `2007_Roughing-It-Up-Including-Jump-Components-in-the-Measurement-Modeling-a__41ca3a.pdf` |
| 2 | Fact or Friction: Jumps at Ultra High Frequency (Christensen, Oomen, Podolskij 2014) | volatility-options-derivatives | `2014_Fact-or-Friction-Jumps-at-Ultra-High-Frequency__c249c1.pdf` |
| 3 | The Drift Burst Hypothesis (Christensen, Oomen, Renò) | market-microstructure | `2026_The-Drift-Burst-Hypothesis__b515c7.pdf` |
| 4 | Stock Price Jumps: News and Volume Play a Minor Role (Joulin, Lefèvre, Grunberg, Bouchaud 2008) | market-microstructure | `2008_Stock-Price-Jumps-News-and-Volume-Play-a-Minor-Role__48c219.pdf` |
| 5 | Do Designated Market Makers Provide Liquidity During Downward Extreme Price Movements? (Bellia, Christensen, Kolokolov, Pelizzon, Renò) | market-microstructure | `2026_Do-designated-market-makers-provide-liquidity-during-downward-extreme__1d0b86.pdf` |
| 6 | Price Drift Before U.S. Macroeconomic News: Private Information About Public Announcements? (Kurov, Sancetta, Strasser, Wolfe 2017) | market-microstructure | `2017_Price-Drift-Before-U-S-Macroeconomic-News-Private-Information-About-Pu__d85676.pdf` |
| 7 | The Overnight Drift (Boyarchenko, Larsen, Whelan 2022) | market-microstructure | `2022_The-Overnight-Drift__403276.pdf` |
| 8 | Frog in the Pan: Continuous Information and Momentum (Da, Gurun, Warachka 2014) | momentum-trend-following | `2014_Frog-in-the-Pan-Continuous-Information-and-Momentum__7202cb.pdf` |
