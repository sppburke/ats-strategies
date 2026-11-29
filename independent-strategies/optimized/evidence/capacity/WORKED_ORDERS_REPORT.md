# How much size can the four NQ strategies finish on time?

The tables report model output on the final quarter of each run’s session calendar. A canceled entry is allowed. A single late mandatory exit fails that size even if the position eventually closes profitably. The conservative deployment rule also requires positive mean net dollars, D ≤ 20% and at least 90% gross Sharpe retention.

## Contracts and capital

| Strategy | Best base feasible N | Best conservative feasible N | Conservative deployment N | Net-risk AUM at deployment ($) | Gap to $50m ($) |
|---|---|---|---|---|---|
| Trend · 1 min | 1 | 0 | 0 | 0 | 50,000,000 |
| Trend · 15 min | 4 | 0 | 0 | 0 | 50,000,000 |
| Strategy115 | 0 | 0 | 0 | 0 | 50,000,000 |
| Strategy134 | 0 | 0 | 0 | 0 | 50,000,000 |

AUM uses sample daily net dollar SD divided by 0.005. Positions of zero contracts carry zero trading risk and support $0 at that risk target. Gross-risk AUM and the variance and covariance of the implementation difference are also in the result files. These are standalone runs with overlapping NQ exposure.

| Base execution frontier | T at max feasible | N feasible | AUM at feasible N ($) | T at best feasible profit | N profit | Best net $/day | AUM at N profit ($) |
|---|---|---|---|---|---|---|---|
| Trend · 1 min | 1 | 1 | 260,700 | 1 | 1 | 27.46 | 260,700 |
| Trend · 15 min | 2 | 4 | 1,011,242 | — | 0 | 0.00 | 0 |
| Strategy115 | 1 | 0 | 0 | — | 0 | 0.00 | 0 |
| Strategy134 | 1 | 0 | 0 | — | 0 | 0.00 | 0 |

A tie on feasible size uses the shortest T. The profit comparison includes cash at zero exposure, then breaks dollar ties toward fewer contracts and less time. Per-horizon AUM at the feasible, profit-optimal and deployment sizes is in each JSON.

## What each strategy can finish

In the frontier tables **F / P / Dpl** means largest contiguous execution-feasible size, profit-optimal feasible size and point-estimate deployment size. A dash denotes an undefined or inapplicable statistic. The final three columns show diagnostic net dollars per day at five intended lots, including executions that missed a deadline. In the best-horizon tables the cells give **T / net dollars per day** for the best observed mean at each requested size, ties to the shorter T. Dense frontier sizes are also shown wherever evaluated. The last column ranks only the schedules that finish on time. A dagger marks a deadline or data failure. Those retrospective comparisons describe delay sensitivity. The training-selected horizon is shown separately.

### Trend · 1 min · `vend1h_Trend_NQ`

The export contains 2,528 round trips at 1-minute fill resolution. The held-out signal window runs from 2024-11-26 through 2026-11-13, with 509 sessions and 588 intended trades. The common accounting calendar ends on 2026-11-16. Across the full calendar, 28 trades (56 legs) lack initial forecast history. The held-out exclusion count is 0. There are 0 unmatched and 0 approximate fill locations across the full run. 0 distinct recorded clock-deadline minutes lack a complete bar.

| T (min) | Base F / P / Dpl | Conservative F / P / Dpl | Sel F / P / Dpl | Base $/day at 5 | Conservative $/day at 5 | Sel $/day at 5 |
|---|---|---|---|---|---|---|
| 1 | 1 / 1 / 0 | 0 / 0 / 0 | 1 / 1 / 0 | -27 | -835 | 295 |
| 2 | 1 / 0 / 0 | 0 / 0 / 0 | 1 / 1 / 0 | -190 | -827 | 112 |
| 3 | 1 / 1 / 0 | 0 / 0 / 0 | 1 / 1 / 0 | -220 | -827 | 73 |
| 5 | 1 / 1 / 0 | 0 / 0 / 0 | 1 / 1 / 0 | -270 | -827 | 1 |
| 10 | 1 / 1 / 0 | 0 / 0 / 0 | 1 / 1 / 0 | -267 | -828 | 4 |
| 15 | 1 / 1 / 0 | 0 / 0 / 0 | 1 / 1 / 0 | -267 | -831 | 3 |
| 20 | 1 / 1 / 0 | 0 / 0 / 0 | 1 / 1 / 0 | -267 | -830 | 3 |
| 30 | 1 / 1 / 0 | 0 / 0 / 0 | 1 / 1 / 0 | -269 | -830 | 1 |

| Intended N | Best base T / $/day | Best conservative T / $/day | Best sel T / $/day | Best on-time T · base / cons / sel |
|---|---|---|---|---|
| 1 | 1 / 27 | 1 / -80 † | 1 / 90 | 1 / — / 1 |
| 2 | 1 / 38 † | 1 / -216 † | 1 / 163 † | — / — / — |
| 3 | 1 / 19 † | 1 / -420 † | 1 / 207 † | — / — / — |
| 5 | 1 / -27 † | 3 / -827 † | 1 / 295 † | — / — / — |
| 10 | 1 / -416 † | 30 / -1,812 † | 1 / 208 † | — / — / — |
| 20 | 1 / -1,793 † | 1 / -3,042 † | 1 / -594 † | — / — / — |
| 50 | 1 / -4,444 † | 1 / -4,173 † | 1 / -2,046 † | — / — / — |
| 100 | 1 / -6,163 † | 1 / -4,173 † | 1 / -3,249 † | — / — / — |

At five lots, the largest earlier-sample base mean selects T=5. Its held-out mean is $-269.6/day, with 0.3% of active exits late. The earlier-sample ranking uses priced opportunities and permits missed deadlines for comparison.

In base at five lots, cancellations move from 2.3% at T=1 to 7.3% at T=5 and 7.3% at T=30. Late active exits move from 1.4% to 0.3% and 0.3%. At T=5 the late-exit counts by first missed control are stop (2).

At T=5, 340 stops with exposure completed in a mean of 1.01 elapsed minutes and a 95th percentile of 1.00. The signed stop fill shortfall averaged 19.61 ticks per stopped lot including spread, impact and latency, before fees.

On these dates the immediate model allows 3 lots at its 10%-per-leg breach allowance and 4 using pooled fills. At N=5 its pooled breach share is 21.2%. The worked feasibility test allows zero late mandatory exits.

The following booked exit dates have initial-history exclusions. 2019-01-03, 2019-01-04, 2019-01-08, 2019-01-09, 2019-01-10, 2019-01-11, 2019-01-14, 2019-01-15, 2019-01-16, 2019-01-18, 2019-01-21, 2019-01-22, 2019-01-23, 2019-01-24, 2019-01-29.

### Trend · 15 min · `par1_Trend_opt`

The export contains 1,200 round trips at 15-minute fill resolution. The held-out signal window runs from 2025-11-26 through 2026-11-13, with 251 sessions and 288 intended trades. The common accounting calendar ends on 2026-11-16. Across the full calendar, 0 trades (0 legs) lack initial forecast history. The held-out exclusion count is 0. There are 0 unmatched and 0 approximate fill locations across the full run. 0 distinct recorded clock-deadline minutes lack a complete bar.

| T (min) | Base F / P / Dpl | Conservative F / P / Dpl | Sel F / P / Dpl | Base $/day at 5 | Conservative $/day at 5 | Sel $/day at 5 |
|---|---|---|---|---|---|---|
| 1 | 1 / 0 / 0 | 0 / 0 / 0 | 1 / 0 / 0 | -848 | -1,835 | -473 |
| 2 | 4 / 0 / 0 | 0 / 0 / 0 | 4 / 0 / 0 | -1,099 | -1,893 | -756 |
| 3 | 4 / 0 / 0 | 0 / 0 / 0 | 4 / 0 / 0 | -1,130 | -1,934 | -802 |
| 5 | 4 / 0 / 0 | 0 / 0 / 0 | 4 / 0 / 0 | -1,119 | -1,857 | -821 |
| 10 | 4 / 0 / 0 | 0 / 0 / 0 | 4 / 0 / 0 | -1,113 | -1,846 | -816 |
| 15 | 4 / 0 / 0 | 0 / 0 / 0 | 4 / 0 / 0 | -1,112 | -1,843 | -815 |
| 20 | 4 / 0 / 0 | 0 / 0 / 0 | 4 / 0 / 0 | -1,111 | -1,841 | -814 |
| 30 | 4 / 0 / 0 | 0 / 0 / 0 | 4 / 0 / 0 | -1,110 | -1,842 | -813 |

| Intended N | Best base T / $/day | Best conservative T / $/day | Best sel T / $/day | Best on-time T · base / cons / sel |
|---|---|---|---|---|
| 1 | 1 / -128 | 1 / -272 † | 1 / -57 | 1 / — / 1 |
| 2 | 1 / -275 † | 1 / -624 † | 1 / -133 † | 15 / — / 15 |
| 3 | 1 / -468 † | 1 / -1,005 † | 1 / -253 † | 2 / — / 2 |
| 4 | 2 / -863 | — | 2 / -594 | 2 / — / 2 |
| 5 | 1 / -848 † | 1 / -1,835 † | 1 / -473 † | — / — / — |
| 10 | 1 / -2,099 † | 20 / -3,668 † | 1 / -1,378 † | — / — / — |
| 20 | 30 / -3,853 † | 30 / -5,925 † | 30 / -3,051 † | — / — / — |
| 50 | 30 / -9,670 † | 1 / -8,755 † | 30 / -7,829 † | — / — / — |
| 100 | 1 / -16,709 † | 1 / -8,755 † | 1 / -13,558 † | — / — / — |

At five lots, the largest earlier-sample base mean selects T=1. Its held-out mean is $-847.9/day, with 1.8% of active exits late. The earlier-sample ranking uses priced opportunities and permits missed deadlines for comparison.

In base at five lots, cancellations move from 2.6% at T=1 to 10.8% at T=5 and 10.8% at T=30. Late active exits move from 1.8% to 0.7% and 0.7%. At T=5 the late-exit counts by first missed control are stop (1), target (1).

At T=5, 176 stops with exposure completed in a mean of 1.01 elapsed minutes and a 95th percentile of 1.00. The signed stop fill shortfall averaged 21.51 ticks per stopped lot including spread, impact and latency, before fees.

On these dates the immediate model allows 3 lots at its 10%-per-leg breach allowance and 4 using pooled fills. At N=5 its pooled breach share is 20.3%. The worked feasibility test allows zero late mandatory exits.

### Strategy115 · `par2_Strategy115Optimized_NQ`

The export contains 2,259 round trips at 73-minute fill resolution. The held-out signal window runs from 2024-11-26 through 2026-11-13, with 509 sessions and 547 intended trades. The common accounting calendar ends on 2026-11-16. Across the full calendar, 23 trades (46 legs) lack initial forecast history. The held-out exclusion count is 0. There are 0 unmatched and 5 approximate fill locations across the full run. 5 distinct recorded clock-deadline minutes lack a complete bar.

| T (min) | Base F / P / Dpl | Conservative F / P / Dpl | Sel F / P / Dpl | Base $/day at 5 | Conservative $/day at 5 | Sel $/day at 5 |
|---|---|---|---|---|---|---|
| 1 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | -362 | -631 | -123 |
| 2 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | -335 | -732 | -159 |
| 3 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | -318 | -682 | -146 |
| 5 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | -265 | -678 | -99 |
| 10 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | -375 | -647 | -199 |
| 15 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | -442 | -649 | -281 |
| 20 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | -441 | -710 | -270 |
| 30 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | -415 | -734 | -223 |

| Intended N | Best base T / $/day | Best conservative T / $/day | Best sel T / $/day | Best on-time T · base / cons / sel |
|---|---|---|---|---|
| 1 | 1 / -40 † | 1 / -107 † | 1 / -1 † | — / — / — |
| 2 | 2 / -84 † | 15 / -257 † | 2 / -19 † | — / — / — |
| 3 | 3 / -129 † | 15 / -371 † | 3 / -31 † | — / — / — |
| 5 | 5 / -265 † | 1 / -631 † | 5 / -99 † | — / — / — |
| 10 | 5 / -871 † | 1 / -700 † | 2 / -419 † | — / — / — |
| 20 | 1 / -1,715 † | 1 / -662 † | 1 / -888 † | — / — / — |
| 50 | 1 / -2,006 † | 1 / -602 † | 2 / -831 † | — / — / — |
| 100 | 1 / -1,967 † | 1 / -602 † | 2 / -763 † | — / — / — |

At five lots, the largest earlier-sample base mean selects T=20. Its held-out mean is $-441.1/day, with 0.2% of active exits late. The earlier-sample ranking uses priced opportunities and permits missed deadlines for comparison.

In base at five lots, cancellations move from 1.3% at T=1 to 0.0% at T=5 and 0.0% at T=30. Late active exits move from 79.7% to 2.7% and 0.2%. At T=5 the late-exit counts by first missed control are session close (15).

The scored trades have no stop exits with executed exposure. Stop duration and conditional overshoot are undefined.

On these dates the immediate model allows 0 lots at its 10%-per-leg breach allowance and 0 using pooled fills. At N=5 its pooled breach share is 84.2%. The worked feasibility test allows zero late mandatory exits.

The following booked exit dates have initial-history exclusions. 2019-01-03, 2019-01-04, 2019-01-07, 2019-01-08, 2019-01-09, 2019-01-10, 2019-01-11, 2019-01-14, 2019-01-15, 2019-01-16, 2019-01-17, 2019-01-18, 2019-01-22, 2019-01-23, 2019-01-24, 2019-01-25, 2019-01-28, 2019-01-29, 2019-01-30.

### Strategy134 · `par2_Strategy134Optimized_NQ`

The export contains 368 round trips at 34-minute fill resolution. The held-out signal window runs from 2024-11-26 through 2026-11-13, with 509 sessions and 106 intended trades. The common accounting calendar ends on 2026-11-13. Across the full calendar, 6 trades (12 legs) lack initial forecast history. The held-out exclusion count is 0. There are 0 unmatched and 1 approximate fill locations across the full run. 0 distinct recorded clock-deadline minutes lack a complete bar.

| T (min) | Base F / P / Dpl | Conservative F / P / Dpl | Sel F / P / Dpl | Base $/day at 5 | Conservative $/day at 5 | Sel $/day at 5 |
|---|---|---|---|---|---|---|
| 1 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 100 | 13 | 128 |
| 2 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 146 | 24 | 194 |
| 3 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 159 | 37 | 216 |
| 5 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 177 | 39 | 237 |
| 10 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 162 | 36 | 232 |
| 15 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 169 | 38 | 239 |
| 20 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 185 | 1 | 246 |
| 30 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 195 | 0 | 248 |

| Intended N | Best base T / $/day | Best conservative T / $/day | Best sel T / $/day | Best on-time T · base / cons / sel |
|---|---|---|---|---|
| 1 | 1 / 40 † | 1 / 11 † | 1 / 57 † | — / — / — |
| 2 | 2 / 77 † | 2 / 20 † | 2 / 106 † | — / — / — |
| 3 | 30 / 117 † | 3 / 33 † | 30 / 148 † | — / — / — |
| 5 | 30 / 195 † | 5 / 39 † | 30 / 248 † | — / — / — |
| 10 | 30 / 318 † | 15 / 55 † | 30 / 452 † | — / — / — |
| 20 | 10 / 534 † | 15 / 60 † | 10 / 723 † | — / — / — |
| 50 | 15 / 710 † | 15 / 60 † | 15 / 1,001 † | — / — / — |
| 100 | 15 / 675 † | 15 / 60 † | 15 / 969 † | — / — / — |

At five lots, the largest earlier-sample base mean selects T=3. Its held-out mean is $158.6/day, with 60.6% of active exits late. The earlier-sample ranking uses priced opportunities and permits missed deadlines for comparison.

In base at five lots, cancellations move from 72.3% at T=1 to 22.6% at T=5 and 3.6% at T=30. Late active exits move from 63.1% to 43.8% and 19.0%. At T=5 the late-exit counts by first missed control are market (42).

The scored trades have no stop exits with executed exposure. Stop duration and conditional overshoot are undefined.

On these dates the immediate model allows 0 lots at its 10%-per-leg breach allowance and 0 using pooled fills. At N=5 its pooled breach share is 100.0%. The worked feasibility test allows zero late mandatory exits.

The following booked exit dates have initial-history exclusions. 2019-01-04, 2019-01-07, 2019-01-14, 2019-01-21, 2019-01-22.

## The exits that set the frontier

The deadline audit replays the first failed base size and one conservative lot at T=30. It inspects the request, forecast allowance, realized allowance, other orders and the actual deadline minute. A late target counts a residual that missed its next-open or session deadline.

| Run | Base N | Late base exits | Conservative N | Late conservative exits | Absent deadline bars |
|---|---|---|---|---|---|
| Trend · 1 min | 2 | stop (1) | 1 | stop (1), target (13) | 0 |
| Trend · 15 min | 5 | stop (1), target (1) | 1 | target (5) | 0 |
| Strategy115 | 1 | session close (1) | 1 | session close (8) | 0 |
| Strategy134 | 1 | market (5) | 1 | market (33) | 0 |

For one-minute Trend, the May 26, 2025 stop had 1.70 contracts of base room. One of two lots filled at the trigger. For 15-minute Trend, the five-lot failures left one contract outstanding at the May 19, 2026 target fallback and the June 12, 2026 stop. The deadline bars were observed.

For Strategy115 the one-lot base failure occurred at the June 12, 2026 close. Of 29 observed minutes in the 30-minute window, five had enough forecast room to request one lot. Maximum throttled headroom was 0.632 contracts. The deadline bar was present and no competing order reserved capacity. The missing interior minute leaves its actual liquidity unknown. For Strategy134 all 30 minutes were present in every one-lot miss. None of the five base or 33 conservative missed windows had enough realized headroom for a contract. Under conservative assumptions, none of those windows had forecast headroom for one either.

## Participation and delay sensitivities

Every row below changes a single assumption at T=5 and N=5 in base. The two cap perturbations scale the worked book and family allowances before flooring and retain the immediate cap on next-open executions. Zero delay substitutes booked decision prices with identical quantities, spreads, impact and fees. The adverse case uses the buy high or sell low for whole-minute executions. All dollar columns are net mean USD per session.

| Run | ½ cap | Baseline | 2× cap | Zero signed delay | Adverse price | Late · ½ cap | Late · baseline | Late · 2× cap |
|---|---|---|---|---|---|---|---|---|
| Trend · 1 min | -267.4 | -269.6 | -269.3 | 29.4 | -1,895.8 | 1.2% | 0.3% | 0.2% |
| Trend · 15 min | -1,118.9 | -1,118.9 | -1,118.0 | -778.5 | -2,860.0 | 1.8% | 0.7% | 0.4% |
| Strategy115 | -404.8 | -264.7 | -249.3 | -209.0 | -1,400.9 | 47.2% | 2.7% | 0.2% |
| Strategy134 | 98.3 | 176.6 | 210.5 | 170.0 | 33.9 | 87.0% | 43.8% | 17.0% |

Across the two Trend runs, doubling the worked cap at this design barely changes mean dollars. Repricing the same fills at zero signed delay moves mean dollars much more. For Strategy134 the cap changes both entry take-up and the set of positions that need exits, so a larger cap need not yield a smaller late-exit *share*. Entry shortfall is canceled lots / intended lots. Late share is late trades / trades with an executed entry.

At the same five-lot base design, the next table reconciles execution channels. Component ticks are quantity-weighted totals divided by entered contracts, covering the round trip. Ordinary delay includes target fallback drift. Stop drift and the stop buffer are separate. Opportunity is signed canceled gross per **intended** contract. Differences in population and calendar settlement mean that the last column cannot simply be added to the other columns.

| Run | Spread | Impact | Fee | Signed delay | Stop drift | Stop buffer | Opportunity / intended |
|---|---|---|---|---|---|---|---|
| Trend · 1 min | 1.77 | 8.61 | 1.00 | 11.13 | 0.07 | 7.08 | 2.56 |
| Trend · 15 min | 1.80 | 9.81 | 1.00 | 13.29 | 0.06 | 8.43 | 2.38 |
| Strategy115 | 3.87 | 9.47 | 1.00 | 2.08 | 0.00 | 0.00 | 0.00 |
| Strategy134 | 6.08 | 11.23 | 1.00 | -1.62 | 0.00 | 0.00 | 7.43 |

### Unknown opening gap at a booked stop

This separate stress debits only lots filled in the trigger minute. For each stop side and clock minute it uses the 95th percentile adverse opening jump from up to 60 earlier matching sessions, with a minimum of 20. Ordinary minutes require a contiguous prior traded minute. Reopens use the preceding session’s close. Cash and extended observations are matched separately. Subsequent stop children retain their realized paths. This quantifies a possible unbooked gap when the true trigger is unknown.

| Five lots, T=5 base | Supported trigger lots / total | Additional ticks / supported trigger lot | Covered additional $/day | Whole-strategy stressed $/day |
|---|---|---|---|---|
| Trend · 1 min | 1,606 / 1,610 | 3.83 | -60.4 | — |
| Trend · 15 min | 815 / 819 | 4.32 | -69.9 | — |

Each Trend run has four unsupported trigger-minute lots on December 24, 2025 at 12:11 CT. Only 14 comparable previous sessions were available. The full stress result is therefore undefined.

## Risk and sampling uncertainty

All fixed schedules use identical calendar sessions and a zero funding benchmark. SD uses one degree of freedom. D is (intended gross − actual net) / intended gross, and retention is net Sharpe / intended gross Sharpe. Sharpe uses 252 sessions per year. Negative or zero gross mean, zero volatility, and missing data make the corresponding ratios undefined. Positive but weak gross means are especially sensitive to sampling.

| Five lots, T=5 base | Net $/day | Daily SD $ | Gross SR | Net SR | D | D 5–95% | Retention | Retention 5–95% | Max drawdown $ | Worst day $ |
|---|---|---|---|---|---|---|---|---|---|---|
| Trend · 1 min | -269.6 | 5,697.8 | 1.51 | -0.75 | 1.45 | 0.87 to 5.87 | -0.50 | -5.42 to 0.15 | 263,554 | -18,633 |
| Trend · 15 min | -1,118.9 | 5,971.9 | -0.41 | -2.97 | — | 2.16 to — | — | — to -1.34 | 303,008 | -19,098 |
| Strategy115 | -264.7 | 10,675.4 | 0.26 | -0.39 | 2.51 | 0.43 to — | -1.49 | — to 0.56 | 273,983 | -65,449 |
| Strategy134 | 176.6 | 3,056.4 | 1.39 | 0.92 | 0.37 | 0.17 to 1.45 | 0.66 | -0.50 to 0.86 | 34,406 | -13,866 |

The paired moving-block bootstrap draws 2,000 vectors of five consecutive sessions, with replacement, without wrapping the calendar, and trims the final block. Every size uses the same sampled dates. It recomputes economic levels inside the observed strict execution frontier. Failing a known hard deadline continues to disqualify a size in every bootstrap draw. Gross-denominator failures count against the uncertainty-based deployment test. A dash in a percentile means the requested tail is undefined. The JSON contains the 10%, 20% and 33% D crossings and contiguous headroom, bootstrap deployment, drawdowns and worst days. Crossing values outside the feasible prefix are undefined, with the bound reported alongside them.

## Execution decisions and limits of the evidence

**Trend, one-minute fills.** Stop liquidation caps the base execution frontier. Compare the first failed size with the five-lot rows above. Working the entry can miss the early move or leave the intended position unfilled before its stop or target. The fixed five-lot delay sensitivity measures that price effect without changing which lots trade. The one-minute control has the largest feasible base mean at one lot. It keeps only 22.2% of gross Sharpe and consumes 77.0% of gross dollars. The conservative run supplies no positive deployment size.

**Trend, 15-minute fills.** Spreading the orders increases the base number that can finish, but the untouched gross trade list already has a negative held-out mean. That makes D and Sharpe retention undefined. The stop and passive fallback constrain larger orders. The evidence supports reporting the execution improvement separately from the negative held-out economics.

**Strategy115.** Clock liquidation dominates the exit list. Starting earlier reduces deadline misses, especially under base caps, but it closes the position earlier in its price path. The five-lot mean and adverse-price stress show the cost of that change. The JSON also identifies individual large-size schedules whose earlier unpriceable liquidation leaves held-out net returns unknown. No tested schedule clears every held-out deadline in conservative.

**Strategy134.** These are signal exits. The five-lot base comparisons show that more working time can recover entry volume and leave a positive net mean. The first-failure and late-exit columns show residual exposure beyond the signal deadline, even at one lot. The result supports further study of a longer signal-exit window only if the strategy genuinely permits those exits. It supplies no strict deployment size.

### Rules used in this replay

1. One intended unit is one lot per exported round trip on the named book, with the export’s direction. A run must pass `parity.valid`. Gross is the full intended signed trade-list P&L on the original exit session. The timeline uses Central minute starts, 1,380 scheduled slots from 17:00, and the inherited fill-resolution-aware locator. An unsupported fill-series resolution yields counts and undefined performance. An observed price match localizes an already recorded decision. It cannot establish the live signal time inside a coarse bar. A missing market-price match uses the inherited approximate location and is counted. An unknown later exit preserves earlier known executions and makes the affected economic result unavailable.
2. A market entry requests the ceiling of remaining lots divided by the original remaining T slots. Missing scheduled slots consume time. No new entry is released in an exit decision minute or after an active clock starts. The unfilled balance is canceled. The model has no independent invalidation signals or intraminute ordering, so same-minute entries earn zero exposure. Both profitable and losing canceled lots retain their signed opportunity cost.
3. Every whole-minute order uses forecast book and family worked headroom. The throttle takes the smaller of forecast and actual volume **in each member book** before combining mini equivalents. It can only cut a release. Integer flooring follows unit conversion. Both sides share headroom, with stops first, other exits next and entries last. Ties use stable activation/input order. Reservations consumed by a request cannot be reassigned using that minute’s eventual passive fills. All orders stay in the exported book.
4. Whole-minute fills use OHLC4 or the adverse high for buys and low for sells. Positive signed delay is a loss. For the T=1 compatibility control, an original leg that fits forecast immediate headroom uses the booked print and must fit both realized immediate and worked headroom. Larger requests execute as worked orders at the minute proxy. An isolated compatible child uses the legacy standalone impact charge. A compatible next-open residual also uses its stand-alone charge. Simultaneous orders still compete for the same market. Partial receipts, intraminute cancellation and settlement across dates can therefore differ from the immediate extrapolation. An isolated same-session in-limit control with actual headroom reconciles to `daily_net(N)[0] × N × tick_value`. The library returns ticks per requested contract. The overnight parity test earns $25 total in both models. Actual marks split it into $22.50 and $2.50 across two sessions, while the immediate model books all $25 on the exit date.
5. Same-direction marketable children share the minute’s aggregate local impact and the larger of local and incremental family parent impact. A trade date starts a fresh episode. The same parent stays together. Other same-side fills separated by at most five scheduled session slots join. Daily family impact inputs freeze at the start. Anchored `sel`, `stress_base` and `stress_cons` deduct the larger fresh one-lot impact from each lot’s batch charge, floored at zero, with unit impact scaling. Splitting a large order can still leave a parent cost. The supplied spreads, fees, stop factors, passive-capture rules and fast multipliers distinguish the five parameter scenarios. Adverse OHLC pricing is an independent switch.
6. A market/strategy-named exit starts on its located decision and tries to finish within T minutes or the earlier session cutoff. A native session-close instruction starts T−1 slots before its known deadline, even for a position whose later recorded exit is a stop or signal. This changes the time at which exposure is closed. A later decision takes control of the remaining balance. All four exports have the setting enabled. If metadata omit it, the default assumes the clock is enabled. A late exit continues under headroom until flat. A stop requests its entire remaining position at the trigger, with a trigger-minute deadline. In the main case its first child uses the booked stop as the unknown trigger midpoint. Later children use their own minute proxies. Every stop lot pays its current scenario volatility buffer. Elapsed stop time includes the trigger minute and closed time across a break. Target fills use the recorded target-touch bar, the inherited through/bin capture rule and available held inventory, with no spread or impact at the limit. Any remainder tries to exit at each later observed open under immediate and worked limits. Its deadline is the first such open or the earlier session cutoff.
7. Cash changes at actual child prices and fees. The ledger marks signed inventory at the final observed close of each session, including reopen gaps on the next date. Summing intraday marked P&L telescopes to the same cash plus inventory difference. Trace mode exposes child fills and the minute-by-minute remaining stop position and mark. No execution debit is subtracted a second time. NaN marks unresolved obligations. The calendar includes idle sessions and reserves the next available settlement session whenever the signal window has a final-date opportunity. A longer actual carry extends the common accounting calendar. The held-out split stays fixed on the original run window. Training comparisons omit the initial period through the last excluded warm-up trade. The conditional full-sample sensitivity keeps the calendar and omits those trades. If a previously open balance becomes unpriceable, later daily net P&L can stay undefined even when the later cohort itself has no missing trades. No execution parameter was estimated on the holdout.
8. Feasibility allows cancellation of entries and requires every mandatory exit to finish on time. Search starts at one and checks each integer to the first failure or the default ceiling of 256 (higher when requested diagnostic sizes require it). The profit optimum includes zero. The full JSON reports the first failure, binding condition and a search-ceiling flag. A single mandatory exit with unknown outcome makes a positive deployment unverified. A known deadline failure at one contract gives zero strict headroom. The higher adverse variance of a delayed, infeasible execution cannot establish deployable AUM.

### What the data can establish

The NQ trade lists carry the same DEC26 label across their multiyear histories. These continuous histories cannot verify actual expiry, roll jumps, quote width, midpoint, queue position, native stop protection, or opening gaps relative to an unrecorded stop trigger. OHLC4 is a proxy for uniform participation. The adverse extreme and zero-delay results express price uncertainty. The intrabar fill price remains unidentified. The fixed holiday/half-day schedule uses the supplied historical classifications and treats unexpected recording outages as a lack of prints. The forecast profiles pool session types at `capacity.py` lines 103–111. These inputs cannot establish that a normal session and a shortened session have the same liquidity. Beyond the supplied calendar coverage ordinary-session hours are an assumption. Full-sample runs with unsupported warm-up trades have undefined unconditional net P&L. A missing intraday bar supplies zero modeled execution, a convention that leaves true executable volume unknown. Excluded dates and covered-only comparisons quantify the coverage change.

For NQ the base/conservative parameter pairs include a worked cap of 3%/1.5%, a fast-cap multiplier of 0.75/0.50, local impact Y of 1.3/2.2, parent impact Y_D of 1.15/1.75, credited micro volume λ of 0.5/0 and target capture η of 0.25/0.10. Spread, the stop buffer κσ, the realized minute price path and turnover near the close also enter the ledger. None of those execution parameters were calibrated to own fills. Obtaining the actual dated contract and roll map, exchange calendars and halt notices, native order types and protection bands, live submit/trigger/cancel/fill timestamps, actual fees and sequenced book/print data would identify these quantities more closely. The alternate OCO branches and signals omitted from the export would also be needed to rerun the strategy after an entry or exit changes. The final quarter is held out for this overlay. Whether the original strategy optimizer used those same dates is unknown.

| T=5, N=5 base | Full intended gross $/day | Full actual net $/day | Covered-only net $/day | Held-out net $/day | Unresolved retained trades at T=5/N=5 | Unpriced frontier rows, all scenarios/sizes |
|---|---|---|---|---|---|---|
| Trend · 1 min | 369.0 | — | -134.9 | -269.6 | 0 | 0 |
| Trend · 15 min | 571.8 | -119.6 | -119.6 | -1,118.9 | 0 | 0 |
| Strategy115 | 173.5 | — | -133.7 | -264.7 | 0 | 26 |
| Strategy134 | 119.1 | — | 68.6 | 176.6 | 0 | 0 |

### Upstream findings

- **Calendar look-ahead, `../lib/capacity.py` lines 143–147 and 184–190.** The last observed bar classifies the morning as cash or extended. Removing only the NQ 15:59 open on November 9, 2026 changes the 08:30 spread from 2.5 to 6 ticks and worked allowance from 140 to 160. Lines 309–313 can also move a clock exit onto the last observed bar when its deadline bar is missing. Use the calendar and the recorded deadline independently of recording outages.
- **Family headroom, lines 208–214 and 379–380.** A conservative mini can miss the micro book’s fast flag when its volume credit is zero. Passive fills also receive only a local realized-volume throttle. Apply the family fast flag and throttle both allowances.
- **Impact and forecast coverage, lines 224–226 and 347–354.** A zero daily volume denominator passes the finite-value coverage check even when J1 is undefined. Its incidence in these runs is unknown. Standalone per-fill impact also starts each child with a new parent. Same-side simultaneous requests need joint pricing and parent history for a worked replay.
- **Later exclusions and target ordering, lines 424–430 and 444–445.** A missing exit profile filters the earlier entry out of the trade list. This is a sample restriction for independent round trips. Applying it to shared execution would retroactively free headroom. The passive room also credits the entire target bar when entry and target coincide.
- **Target residuals and daily settlement, lines 469–470, 511–521 and 537–544.** The immediate diagnostic charges the whole residual at one subsequent open, flags the participation overrun and can move a later debit onto the selected trade day. A daily inventory ledger is needed to measure how long the actual residual remains open and on which date its P&L accrues.

## Reproduction

Run in this directory with the supplied Python environment. Each frontier command prints the sizes, cost components, stop statistics and levels, and writes its named JSON. The default also includes the two anchored stress scenarios and a separate base adverse-price stress. JSON null denotes an undefined numeric result (NaN in Python).

```bash
export OPENBLAS_NUM_THREADS=1
python3 -B worked.py vend1h_Trend_NQ --sensitivity
python3 -B worked.py par1_Trend_opt --sensitivity
python3 -B worked.py par2_Strategy115Optimized_NQ --sensitivity
python3 -B worked.py par2_Strategy134Optimized_NQ --sensitivity
python3 -B audit_inputs.py
python3 -B audit_inputs.py --deadlines
python3 -B audit_inputs.py --stop-gaps
python3 -B audit_inputs.py --ledger par1_Trend_opt --size 50 --horizon 5
python3 -B test_worked.py
PYTHONPATH=../lib python3 -B -c 'import unittest,test_capacity; from pathlib import Path; test_capacity.capacity.CACHE_DIR=Path.cwd(); unittest.main(module=test_capacity)'
sed -n '35,54p' ../lib/capacity.py
cat ../capacity/capacity_params.json
python3 -B make_report.py
```

The default six-scenario one-minute Trend run took 62.70 seconds with the local compiled cache. The command was `OPENBLAS_NUM_THREADS=1 /usr/bin/time -f '%e seconds, %M KiB' -o .cache/default.time python3 worked.py vend1h_Trend_NQ --output .cache/default.json > .cache/default.log`. Its main frontier values matched the run with sensitivity probes enabled.

The worked suite passed all 24 tests. The unchanged immediate-model suite passed all 26. The worked checks include ES/MES fee and dollar multipliers, mini/micro throttling, parent impact, future-bar mutation, target fallback, same-minute conflicts, the overnight mark and DST elapsed time.

The independent child-ledger audit reconstructed 10,169 fills and 56,955 contracts on each side. 8 sessions ended with open inventory. The maximum daily difference was $1.8e-08, and the total gross-minus-net reconciliation differed by $1.5e-08. The audit found 0 forecast or realized headroom breaches.
