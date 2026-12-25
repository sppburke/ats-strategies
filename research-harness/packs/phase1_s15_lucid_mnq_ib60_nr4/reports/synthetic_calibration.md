# HOLD_SYNTHETIC · MNQ IB60

4 complete independent paired histories. Annual figures are equal-weight means across histories and both eras. Each cell is after tax and bank settlement across five slots, with 252 sessions per year. Outlay averages each cell’s mean of the largest 5% of wallet draws. Ruin is the maximum unrounded frequency in the displayed scenario.

The screen samples one of 43 or 32 stride-21 starts per redraw. Full-stride power is unresolved. A zero pass count here cannot rule out a small sleeve effect. No host reservation, real bars or holdout were used.

## Main · 21-session blocks

| Arm | $/yr | $/day | Δ stock | Δ policy | Half $/yr | Half Δ stock | Half Δ policy | Outlay | Ruin | Screen passes |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| incumbent_v9 | 2544.10 | 10.0956 | 0.00 | -7493.70 | 92.87 | 0.00 | -2613.16 | 1633.30 | 0.0 | — |
| policy_only | 10037.81 | 39.8326 | 7493.70 | 0.00 | 2706.02 | 2613.16 | 0.00 | 2161.00 | 0.0 | — |
| q40 | 13355.16 | 52.9966 | 10811.05 | 3317.35 | 4161.80 | 4068.93 | 1455.77 | 2161.00 | 0.0 | 0/4 |
| nr4 | 11720.96 | 46.5117 | 9176.86 | 1683.15 | 3325.41 | 3232.54 | 619.38 | 2161.00 | 0.0 | 0/4 |
| nr7 | 11188.87 | 44.4003 | 8644.77 | 1151.06 | 3039.86 | 2946.99 | 333.84 | 2161.00 | 0.0 | 0/4 |

No trade has zero cash, outlay and ruin. The stock target is $1,900–$2,500 base and $90–$110 half-edge.

## World checks

| World | Arm | Base | Δ policy | Half | Half Δ policy | Positive vs policy in both | Joint passes |
|---|---|---:|---:|---:|---:|---:|---:|
| Main | policy_only | 10037.81 | 0.00 | 2706.02 | 0.00 | 0/4 | 0/4 |
| Main | q40 | 13355.16 | 3317.35 | 4161.80 | 1455.77 | 4/4 | 0/4 |
| Main | nr4 | 11720.96 | 1683.15 | 3325.41 | 619.38 | 3/4 | 0/4 |
| Main | nr7 | 11188.87 | 1151.06 | 3039.86 | 333.84 | 2/4 | 0/4 |
| Strong | policy_only | 9859.51 | 0.00 | 2585.18 | 0.00 | 0/4 | 0/4 |
| Strong | q40 | 17904.89 | 8045.38 | 7612.39 | 5027.22 | 4/4 | 0/4 |
| Strong | nr4 | 15136.38 | 5276.86 | 5489.41 | 2904.24 | 4/4 | 0/4 |
| Strong | nr7 | 13639.40 | 3779.88 | 4553.70 | 1968.52 | 4/4 | 0/4 |
| Null | policy_only | -1857.24 | 0.00 | -1925.91 | 0.00 | 0/4 | 0/4 |
| Null | q40 | -1887.93 | -30.70 | -1960.64 | -34.73 | 0/4 | 0/4 |
| Null | nr4 | -1900.96 | -43.72 | -1968.06 | -42.15 | 1/4 | 0/4 |
| Null | nr7 | -1872.17 | -14.93 | -1949.72 | -23.81 | 1/4 | 0/4 |
| SleeveNull | policy_only | 10081.19 | 0.00 | 2710.79 | 0.00 | 0/4 | 0/4 |
| SleeveNull | q40 | 8518.93 | -1562.26 | 1720.45 | -990.33 | 0/4 | 0/4 |
| SleeveNull | nr4 | 8822.52 | -1258.66 | 1975.34 | -735.45 | 0/4 | 0/4 |
| SleeveNull | nr7 | 9127.85 | -953.33 | 2051.69 | -659.10 | 0/4 | 0/4 |

## Main stress means in dollars per fleet year

| Scenario | v48/v9 | Policy | Q40 | NR4 | NR7 |
|---|---:|---:|---:|---:|---:|
| base | 2544.10 | 10037.81 | 13355.16 | 11720.96 | 11188.87 |
| half_edge | 92.87 | 2706.02 | 4161.80 | 3325.41 | 3039.86 |
| all_in_3.30 | 1932.65 | 8420.00 | 11133.06 | 9634.39 | 9169.41 |
| track2_2tick | 2257.72 | 9173.15 | 12059.67 | 10551.99 | 10099.36 |
| track2_4tick | 2012.45 | 8400.75 | 10743.96 | 9409.74 | 8993.97 |
| list_223 | 2239.91 | 9607.77 | 12939.27 | 11296.90 | 10763.44 |
| measured_1 | 2344.95 | 9509.17 | 12593.43 | 10969.85 | 10484.34 |
| target_first | 2544.10 | 10037.81 | 13355.16 | 11720.96 | 11188.87 |

## Calibration and attribution

Stock averaged $2,544.10 base and $92.87 under half-edge. The stock calibration misses at least one target. The cash levels are illustrative.

No-trade cash is zero under every pricing assumption. The tables below separate the policy comparison from the screen’s significance requirement.

| World | Arm | Trades per 252 | Points per trade | SD of yearly cash | No payouts |
|---|---|---:|---:|---:|---:|
| Main | policy_only | 0.00 | — | 13159.26 | 44.83% |
| Main | q40 | 37.69 | 6.546 | 14299.35 | 38.65% |
| Main | nr4 | 22.86 | 5.341 | 13835.03 | 41.82% |
| Main | nr7 | 15.99 | 4.793 | 13642.49 | 42.72% |
| Strong | policy_only | 0.00 | — | 13098.70 | 45.42% |
| Strong | q40 | 37.69 | 15.190 | 14849.60 | 30.17% |
| Strong | nr4 | 22.86 | 13.950 | 14623.33 | 34.59% |
| Strong | nr7 | 15.99 | 12.847 | 14330.05 | 37.50% |
| Null | policy_only | 0.00 | — | 1222.25 | 98.40% |
| Null | q40 | 52.11 | -0.199 | 1315.50 | 98.33% |
| Null | nr4 | 32.62 | -0.306 | 1167.73 | 98.57% |
| Null | nr7 | 23.71 | 0.070 | 1265.45 | 98.37% |
| SleeveNull | policy_only | 0.00 | — | 13173.14 | 44.70% |
| SleeveNull | q40 | 37.53 | -0.000 | 12531.74 | 50.42% |
| SleeveNull | nr4 | 22.82 | -0.603 | 12687.12 | 49.28% |
| SleeveNull | nr7 | 15.95 | -0.657 | 12845.66 | 47.94% |

Trade counts are generic events only. Gross points describe one micro before account limits. Cash SD and no-payout rates are averages of the individual history and era statistics.

## What was measured

- The study uses synthetic one-minute MNQ paths only. `synthetic.py` models opening impulses, later breaks and quiet auctions with persistent volatility, tick-rounded OHLC, varying volume and a 16% increase in scale in era two. A day draws one latent type. Quiet auctions break at a random minute from 1041 through 1063. Innovations after that break have directional drift 0.24 in Main, 0.60 in Strong and zero in both controls. The generator uses prescribed price excursions, including late range expansion. It is stylized and its simulated profits are conditional on these inputs.
- Twelve independent seeds were specified, with the same shocks across worlds within a seed. Main, Strong and SleeveNull use the same incumbent impulse probability 0.524 (0.504 in warm-up). The zero drift in SleeveNull removes the new signal's planted edge. It does not force sample P&L to zero. The shared bar path can transmit differences through the yardstick, earlier incidental entries and later signals. Null uses a driftless walk on incumbent trend days after minute 960 as well. No outcome is inserted into the fleet ledger.
- The calibration pilot varied only incumbent path inputs against stock cash. The paper search preceded signal design. The installed FTS database reported 14,206 documents. `HYPOTHESIS.md` records the applicable evidence and its limits.
- Every history uses 180 warm-up sessions and 900 plus 668 scored sessions. Bridge tape construction and pricing use the native VORB and VBreak2 signals and the friction version 4 causal half-edge shift. Each candidate has zero generic position overlap with either incumbent. A later incumbent signal on the same calendar day is allowed. The calibration asserts this ordering and the funded exit on all tapes. The generic measured profile is the harness VBreak2 proxy.
- Stock runs through `simulate_fleet_batch`. All synchronized accounts launch, size and retire together. One representative state uses the harness evaluation, funded-day and settlement routines. At most two cohorts fit, so even list fees plus VPS leave $2,170 in a $5,000 wallet before receipts. The simulation verifies the first 32 paths of every candidate cell against the full engine for bank cash, wallet low, ruin and payout count to $0.00000001.

## Uncertainty and reproducibility

Each of 6,000 circular-block redraws uses a common randomly sampled start on the 21-session lattice. The full 43 or 32 starts per redraw would require 972 million annual fleet evaluations. This run samples 25.92 million for 12 histories, before parity checks. The estimator preserves expected annual cash but adds start variation to the distribution. Its intervals, adjusted p-values and pass rates are screening diagnostics only. Full stride-21 power requires averaging all starts within each redraw.

`summarize.py` applies the bridge verdict logic without secondary confirmation, using the 13th study threshold of 0.0005494505494505495, both blocks on base, mandatory stresses at L=21, target-first stability and all-arm Romano–Wolf adjustment against stock and zero. The extra gate requires strictly positive differences against stock, policy_only and no trade on base and half-edge in every relevant era and block, plus exact zero ruin in every candidate row. The policy control cannot itself qualify. Any SleeveNull pass vetoes advancement. A zero pass count under the noisy screen offers limited information about false admissions.

To reproduce the four completed seeds, run `python3 -B calibrate.py --histories 4` and then `python3 -B summarize.py` from the pack. The raw CSV retains unrounded paired differences and risk by seed, world, scenario, block, era and arm. The no-trade baseline is identically zero. P-values are meaningful only for arms included in their respective test family. `decisions.csv` records reasons. `power.csv` contains counts over completed histories. `scenario_means.csv` contains all world averages. The host runner alone uses all starts and both real development feeds. The JSON preview spends no reservation.

## Original run coverage

The 12-minute limit includes design, literature work, the benchmark, compilation, pilot and tests. The first Main run took 44.29 seconds including compilation. Four seeds completed across all four worlds in 212.32 seconds of the final sweep. The remaining eight paired histories were cut for time. Each completed seed contributes 360 rows, including both blocks and all eight requested scenarios at the main block. The four completed histories represent 8.64 million fleet years and 36,864 parity checks. The 12-seed stock-only pilot in `stock_pilot.csv` used 100 redraws, all stride starts and an earlier 0.520 incumbent probability. Its rounded observations informed generator calibration only and are excluded from all reported comparisons.

NR4 cut no-payout years from 44.83% to 41.82% in Main, but annual cash dispersion rose from $13,159 to $13,835. Requiring NR4 removed about 15 entries a year compared with Q40 and reduced the mean half-edge increment by $836.39. NR4 beat the policy in every required base and half-edge cell for three of four seeds. No arm met the joint significance screen. SleeveNull produced no false admissions in the four paired histories.

The decision is HOLD. The missing histories and single-start approximation preclude an admission regardless of simulated cash. No synthetic result certifies a real-world payout or zero probability of ruin.
