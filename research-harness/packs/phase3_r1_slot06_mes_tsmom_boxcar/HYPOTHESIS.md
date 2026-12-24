# MES momentum into the S&P 500 cash close

Phase 3 · Slot 6 · BoxcarPrime $50K · `standalone` · **PROVISIONAL_PARTIAL_CONFIRMATION**

Family `mes_intraday_tsmom_boxcar` · Mechanism `mes_rest_of_day_last_half_hour_momentum_v1` · Zero prior trials · `s=1` · `α₁=0.05`

## Why follow the move?

After a large move, dealers hedging short gamma and leveraged funds resetting exposure may need to buy into a rise or sell into a fall. Their closing deadline can make them willing to pay for liquidity. We expect continuation over the final 30 minutes. Long-gamma hedging, earlier execution and costs could erase the effect.

[Gao, Han, Li and Zhou (2018)](https://www.sciencedirect.com/science/article/pii/S0304405X18301351) use the move from the prior close through 10:00 ET to forecast SPY's last half hour. The local paper reports higher out-of-sample R² for SPY (1.4%) than QQQ (0.7%) for this predictor, with different sample periods (Table 1 and §6.2). We keep the forecast window and use the broader futures predictor through 15:30 ET from [Baltussen, Da, Lammers and Martens (2021), §§3–4](https://academicweb.nd.edu/~zda/intramom.pdf). No observed gamma input is needed.

## Frozen rule

Use one-minute MES bars on the pinned CME equity index calendar. One tick is 0.25 points or $1.25 at $5 per point. Screen each feed separately before indicators, requiring the harness endpoints and minutes 1290–1320. Warm up 30 sessions per feed.

1. At 14:30 CT (1290), subtract the MES close at the previous scheduled stock-market close (1320, or 1140 on a 1155 half-day). Skip short sessions and missing references. On unadjusted MES only, remove intervening steps at 00:00 UTC using the nearest observations within 30 minutes on each side. Missing pairs contribute zero. This roll proxy can remove genuine jumps or miss rolls at other times.
2. If the absolute move reaches the threshold, enter once at the next open (1291), long on a rise and short on a fall. Multiply the mean high–low range of the prior 20 complete 1291–1320 windows by the stop fraction. Round to whole ticks, ties to even, with a **16-tick floor**. Use `target_ticks=0` and exit by 15:00 CT (1320). Account evaluation goals and risk limits still apply. All indicators use price differences.

| Four combinations | Ordered levels | Expected effect |
|---|---|---|
| Minimum absolute move | 15, 25 points | Fewer signals at 25, potentially stronger hedging pressure |
| Stop fraction | 0.50, 0.80 | Wider stops reduce early exits and may reduce size |

## Economic test and falsifier

Compare five slots through evaluation, funding, replacement and settlement against `no_trade` ($0). Freeze the default policy, $5,000 wallet, provisional $145 evaluation, 40-micro ceiling, two-session settlement, $50 monthly VPS and 39% tax assumption. Require **$1,250 annual after-tax fleet cash** (`delta_min`, $250 per slot for new code), ruin ≤5% (`max_ruin_prob`) and mean outlay in the worst 5% of paths ≤$2,500 (`max_outlay`).

- Score 2020–2023 and January 2024 through July 2026 separately. Use seed 20261222, B=1,000 paired circular draws, 252-session horizon and stride, blocks 21 and 63. The same arm must clear the cash hurdle with a positive simultaneous lower bound and unrounded Romano–Wolf adjusted p ≤ 0.10 / [s(s+1)] in all four primary base cells.
- At block 21 require the risk caps, nonnegative adjacent arms, nonnegative confirmation on both common-date slices and positive cash under each mandatory stress in both eras. Base costs $1.88 round trip with zero added slip. Separately test causal half-edge in absolute ticks, $3.30 all-in, and $1.88 plus one (MES default) or two ticks per side. A target-first verdict flip yields `INSUFFICIENT_EVIDENCE`.
- A failed stress, risk breach or 90% interval ending below $1,250 falsifies the economic case. Preserve the harness verdict. Stop without retuning on `KEEP` or `INSUFFICIENT_EVIDENCE`. Partial coverage blocks action even on statistical `CHANGE`.

Primary back-adjusted MES and secondary unadjusted MES share only screened, warmed dates within 2025-05-21 through 2026-07-31. Align the unchanged MNQ incumbent by trading date separately. Report each arm's common sessions, trade and overlap counts, overlap rate, Jaccard, one-micro daily net correlation and mean MES net on losing MNQ days. Use non-overlapping executions and zero on inactive common dates. No incumbent sleeve enters the MES fleet.

## Synthetic power at study 1

At [Baltussen et al.'s Table 7](https://academicweb.nd.edu/~zda/intramom.pdf#page=13) slopes, **0 of 32** histories reached statistical `CHANGE`. No arm met the $1,250 hurdle in both eras even at block 21. The one-sided 95% binomial upper limit is 8.9% under this model. Simulated gross gains of 5.73–7.50 ticks per trade coincided with mean annual fleet losses of $798–$930 across the eight arm/era cells. This is a low-power design at the published effect size. It gives no real-bar verdict.

Use 32 histories per effect (seeds 1000–1031) with 58 points daily volatility, clustering, scaled Student-t(5) shocks and 9% of variance in the closing window. Apply a latent slope of 0.0663 on about 48% of days and 0.0082 otherwise. Run the full lifecycle with B=1,000, checking the necessary base hurdle before the remaining gates. At triple slopes, 22/32 histories cleared the base hurdle and 0/32 passed all gates. See [synthetic checks](reports/synthetic_checks.md) for controls, assumptions and reproduction.

## Prior exposure and boundaries

The registry lists rejected MNQ momentum and last-half-hour rules under R173. This authorized family tests the published prior-close MES predictor independently of those rules, VORB and VBreak2. Earlier work saw the 18-future archive including MES and MNQ through 2026-12-08. Treat it as retrospective. Only synthetic bars were used here.

A host reservation binds the three development slices in `build_design()` through 2026-07-31. The cutoff is 2026-08-01 00:00 UTC. Keep later exchange files, raw `*_Minute1_*.csv`, `*_m1.parquet`, `*_1min.csv`, derived session-volume files and holdouts excluded. Zero holdout looks. Phase 4 and deployment remain locked.
