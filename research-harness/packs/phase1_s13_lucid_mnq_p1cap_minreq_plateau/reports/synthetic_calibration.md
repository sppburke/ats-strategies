# Stage 1 synthetic calibration

**HOLD_SYNTHETIC**

The three-start screen cannot establish a full stride-21 admission rate for the 12 histories.

Screened all 12 planned histories. The screen finished in 195.1 s. The calibration window including concurrent checks was about 428 s, excluding development and pilots. The Main and Strong full checks timed out. Only the Null full check completed.

## What changed in the Main screen

The incumbent averaged $4,937.09 per year. Enabling the $1,500 P1 cap changed annual base cash by $+161.71 at the $1,500 minimum and $+206.42 at the $2,000 minimum. The corresponding half-edge changes were $+125.26 and $+138.84.

With P1 capped, increasing the request minimum changed base cash by $+20.62 a year and helped in 4/7 histories. Under half edge it changed cash by $-101.19. Both minimums permit repeat requests below $2,500. This grid cannot identify the effect of waiting for the full $2,500. The arm-to-arm differences are descriptive. The adjusted tests compare each arm to the two baselines.

## Method

The 252-session outcome is whole-fleet bank cash after fees and tax. No trade earns $0.
This is a synthetic experiment on LucidPro $50K DLL_OFF with five slots. It uses the unchanged
FastEval50K v48 and FastFunded50K v9 events and no overlay. No market, holdout or live calibration
files enter the experiment. Gate D remains uncalibrated.

Each independent seed generates 180 warm-up and 900 + 668 scored weekday sessions.
The tick-rounded minute paths have random opening gaps, daily lognormal volatility, higher
cash-session variance, stochastic wicks and volume, and a common Gaussian direction per cash
session. Trend scales that direction in points per minute. The Main value 0.36 was calibrated
on incumbent pilot cash with these seeds, so its fit to the target is in-sample. Strong uses
0.48 and Null uses zero. The secondary feed applies synthetic quarterly price adjustments and
independent volume noise to the same underlying history. It tests feed sensitivity without
providing independent market confirmation.

FRICTION_VERSION = 4, B = 6,000, s = 13, α = 0.0005494505494505495, paired seed 20261222.
The bridge evaluates all four candidates against both baselines at blocks 21 and 63.
The main block has the eight requested scenarios and a secondary base check. The other
block tests primary base. The bridge tests a $500 minimum annual fleet gain, the worker
default. The $2,500 relative outlay allowance and $5,000 absolute ceiling apply to base.
The separate exact-zero veto covers every cell. At most two synchronized purchases of five
accounts each plus twelve $50 VPS bills cost $2,161 in base or $2,830 at the $223 list fee.
No candidate can exhaust its $5,000 wallet through these charges.

Full stride-21 int64 index matrices occupy 520,128,000 and 387,072,000 bytes.
At 939 and 675 sessions the bounds are 544,320,000 and 399,168,000 bytes, each below 1 GiB.
The synthetic adapter caches contiguous v48 evaluation prefixes and groups synchronous slots.
It uses the harness funded-day kernel and compares cash, low wallet, ruin and payouts with
the original simulator on a sample of paired paths per cell. For this incumbent-only tape,
the bridge's target-first switch is inactive in the legacy execution branch. The adapter
checks priced and evaluation arrays for identity before reusing base outcomes. The host
entry point uses the original bridge without these substitutions.

The time-limited screen uses all 6,000 circular era draws but samples three evenly spaced
starts after a uniform random rotation of each replicate's stride-21 grid. The starts are
paired across arms and scenarios. This approximation changes replicate uncertainty. The
separate full checks use the original harness bootstrap with every start. The 15-minute
budget precluded all 12 full checks. Only completed histories are reported.

The adapter matched the reference on 14,040 sampled path comparisons across completed runs. Each comparison covered owner cash, wallet low, ruin and payout count.

## Full stride-21 checks

Completed 1 of 12 histories using all 43 and 32 annual starts. The combined full-panel rate remains unknown. These checks are separate from the screen below. Each repeats a screen seed and adds no independent history.

| Group / seed | Arm | Base | Per day | Δ base | Half edge | Δ half | Base tail | Max tail | Max p_ruin | Both neighbor checks | Gate pass |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| Null / 73411 | incumbent_v9 | -1,116.91 | -4.43 | 0.00 | -1,118.42 | 0.00 | 1,522.93 | 2,092.79 | 0.0005729166666666667 |  |  |
| Null / 73411 | p1_0_m1500 | -1,921.86 | -7.63 | -804.95 | -1,927.30 | -808.88 | 2,161.00 | 2,830.00 | 0.0 | False | False |
| Null / 73411 | p1_0_m2000 | -1,933.05 | -7.67 | -816.14 | -1,938.35 | -819.93 | 2,161.00 | 2,830.00 | 0.0 | False | False |
| Null / 73411 | p1_1500_m1500 | -1,897.25 | -7.53 | -780.34 | -1,904.22 | -785.80 | 2,161.00 | 2,830.00 | 0.0 | False | False |
| Null / 73411 | p1_1500_m2000 | -1,911.18 | -7.58 | -794.27 | -1,917.35 | -798.94 | 2,161.00 | 2,830.00 | 0.0 | False | False |

### Full checks by history

- Null 73411 had 0/4 passing arms. Bridge lead `p1_1500_m1500` returned `KEEP` ([vs_inc] early L=21: 90% CI ends below delta_min · [vs_inc] late L=21: 90% CI ends below delta_min. All reasons appear in `metrics.json`).

## Three-start screen

All following tables use only the reduced screen. Its p-values, gate counts and cash estimates can change with full sampling. In particular, fewer starts can raise the variance of replicate means.

## Review rule and screen results

The study needs all starts for 7 Main, 3 Strong and 2 Null histories to estimate the requested admission rates. The Main calibration target is $4,700–$5,300. My proposed review convention for a complete panel is to rank by Main cash among arms passing a majority of Main and Strong histories, no Null histories, and the exact zero-ruin veto everywhere. The harness decides each history separately.

A gate pass requires the bridge CHANGE verdict for that history, both adjacency checks and exactly zero observed ruin in every row for that arm, including diagnostics. The bridge includes both baselines, statistical, risk, stress, secondary and target-first checks. Zero observed ruin cannot prove a population risk bound.

### Descriptive Main leader and its neighbors

`p1_1500_m2000` has Main mean $17,241.44. Its two single-axis neighbors are `p1_0_m2000` and `p1_1500_m1500`. For each history, harness.stats.adjacent_grid_check requires both neighbors' worst-era primary base gains at block 21 to be nonnegative against each baseline.

- Main supports the local plateau in 7/7 histories.
- Strong supports the local plateau in 3/3 histories.
- Null supports the local plateau in 0/2 histories.

## Fleet cash and risk

Dollar means weight primary block-21 eras equally within each history and histories equally within each group. Cash is after-tax and bank-settled over 252 sessions. Each delta uses the incumbent in the same scenario. Base tail is the larger of the two primary block-21 era means of the largest 5% of outlays, then maximized across histories. All-cell maxima also include the second block, stresses, diagnostics and secondary feed. CSV and JSON retain unrounded metrics.

| Group | Arm | Base | Per day | Δ base | Half edge | Δ half | Base tail | Max tail, all cells | Max p_ruin |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Main | incumbent_v9 | 4,937.09 | 19.59 | 0.00 | 409.04 | 0.00 | 1,881.11 | 2,725.48 | 0.0008333333333333334 |
| Main | p1_0_m1500 | 17,059.11 | 67.69 | 12,122.02 | 4,319.25 | 3,910.20 | 2,161.00 | 2,830.00 | 0.0 |
| Main | p1_0_m2000 | 17,035.01 | 67.60 | 12,097.92 | 4,204.47 | 3,795.43 | 2,161.00 | 2,830.00 | 0.0 |
| Main | p1_1500_m1500 | 17,220.82 | 68.34 | 12,283.73 | 4,444.51 | 4,035.46 | 2,161.00 | 2,830.00 | 0.0 |
| Main | p1_1500_m2000 | 17,241.44 | 68.42 | 12,304.34 | 4,343.32 | 3,934.27 | 2,161.00 | 2,830.00 | 0.0 |
| Strong | incumbent_v9 | 6,328.97 | 25.11 | 0.00 | 2,594.71 | 0.00 | 1,314.78 | 1,988.81 | 0.00011111111111111112 |
| Strong | p1_0_m1500 | 22,974.11 | 91.17 | 16,645.14 | 10,917.84 | 8,323.13 | 2,161.00 | 2,830.00 | 0.0 |
| Strong | p1_0_m2000 | 23,077.28 | 91.58 | 16,748.31 | 10,796.51 | 8,201.80 | 2,161.00 | 2,830.00 | 0.0 |
| Strong | p1_1500_m1500 | 23,021.57 | 91.36 | 16,692.60 | 11,113.05 | 8,518.34 | 2,161.00 | 2,830.00 | 0.0 |
| Strong | p1_1500_m2000 | 23,184.96 | 92.00 | 16,855.99 | 11,022.38 | 8,427.67 | 2,161.00 | 2,830.00 | 0.0 |
| Null | incumbent_v9 | -1,130.39 | -4.49 | 0.00 | -1,136.03 | 0.00 | 1,537.38 | 2,114.78 | 0.001 |
| Null | p1_0_m1500 | -1,954.46 | -7.76 | -824.07 | -1,975.44 | -839.41 | 2,161.00 | 2,830.00 | 0.0 |
| Null | p1_0_m2000 | -1,963.51 | -7.79 | -833.12 | -1,983.77 | -847.74 | 2,161.00 | 2,830.00 | 0.0 |
| Null | p1_1500_m1500 | -1,941.65 | -7.70 | -811.26 | -1,963.07 | -827.04 | 2,161.00 | 2,830.00 | 0.0 |
| Null | p1_1500_m2000 | -1,951.01 | -7.74 | -820.62 | -1,971.45 | -835.42 | 2,161.00 | 2,830.00 | 0.0 |

## Diagnostic gate counts

| Group | Arm | Bridge CHANGE | Exact zero | Adj. vs incumbent | Adj. vs zero | Gate pass |
|---|---|---:|---:|---:|---:|---:|
| Main | p1_0_m1500 | 0/7 | 7/7 | 7/7 | 7/7 | 0/7 |
| Main | p1_0_m2000 | 0/7 | 7/7 | 7/7 | 7/7 | 0/7 |
| Main | p1_1500_m1500 | 0/7 | 7/7 | 7/7 | 7/7 | 0/7 |
| Main | p1_1500_m2000 | 0/7 | 7/7 | 7/7 | 7/7 | 0/7 |
| Strong | p1_0_m1500 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| Strong | p1_0_m2000 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| Strong | p1_1500_m1500 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| Strong | p1_1500_m2000 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| Null | p1_0_m1500 | 0/2 | 2/2 | 0/2 | 0/2 | 0/2 |
| Null | p1_0_m2000 | 0/2 | 2/2 | 0/2 | 0/2 | 0/2 |
| Null | p1_1500_m1500 | 0/2 | 2/2 | 0/2 | 0/2 | 0/2 |
| Null | p1_1500_m2000 | 0/2 | 2/2 | 0/2 | 0/2 | 0/2 |

## Histories

Each arm shows its bridge verdict and whether it passed all checks.

| Group | Seed | Trend | p1_0_m1500 | p1_0_m2000 | p1_1500_m1500 | p1_1500_m2000 | Gate pass |
|---|---:|---:|---|---|---|---|---:|
| Main | 73401 | 0.36 | INSUFFICIENT_EVIDENCE / fail | INSUFFICIENT_EVIDENCE / fail | INSUFFICIENT_EVIDENCE / fail | INSUFFICIENT_EVIDENCE / fail | 0/4 |
| Main | 73402 | 0.36 | INSUFFICIENT_EVIDENCE / fail | INSUFFICIENT_EVIDENCE / fail | INSUFFICIENT_EVIDENCE / fail | INSUFFICIENT_EVIDENCE / fail | 0/4 |
| Main | 73403 | 0.36 | INSUFFICIENT_EVIDENCE / fail | INSUFFICIENT_EVIDENCE / fail | INSUFFICIENT_EVIDENCE / fail | INSUFFICIENT_EVIDENCE / fail | 0/4 |
| Main | 73404 | 0.36 | INSUFFICIENT_EVIDENCE / fail | INSUFFICIENT_EVIDENCE / fail | INSUFFICIENT_EVIDENCE / fail | INSUFFICIENT_EVIDENCE / fail | 0/4 |
| Main | 73405 | 0.36 | INSUFFICIENT_EVIDENCE / fail | INSUFFICIENT_EVIDENCE / fail | INSUFFICIENT_EVIDENCE / fail | INSUFFICIENT_EVIDENCE / fail | 0/4 |
| Main | 73406 | 0.36 | INSUFFICIENT_EVIDENCE / fail | INSUFFICIENT_EVIDENCE / fail | INSUFFICIENT_EVIDENCE / fail | INSUFFICIENT_EVIDENCE / fail | 0/4 |
| Main | 73407 | 0.36 | INSUFFICIENT_EVIDENCE / fail | INSUFFICIENT_EVIDENCE / fail | INSUFFICIENT_EVIDENCE / fail | INSUFFICIENT_EVIDENCE / fail | 0/4 |
| Strong | 73408 | 0.48 | CHANGE / pass | CHANGE / pass | CHANGE / pass | CHANGE / pass | 4/4 |
| Strong | 73409 | 0.48 | CHANGE / pass | CHANGE / pass | CHANGE / pass | CHANGE / pass | 4/4 |
| Strong | 73410 | 0.48 | CHANGE / pass | CHANGE / pass | CHANGE / pass | CHANGE / pass | 4/4 |
| Null | 73411 | 0.0 | KEEP / fail | KEEP / fail | KEEP / fail | KEEP / fail | 0/4 |
| Null | 73412 | 0.0 | KEEP / fail | KEEP / fail | KEEP / fail | KEEP / fail | 0/4 |

## Paired Main contrasts

Cells show base / half-edge cash differences in dollars for a minimum increase from $1,500 to $2,000 or enabling the $1,500 cap. These are descriptive differences.

| Seed | Raise minimum, cap off | Raise minimum, cap $1,500 | Enable cap, minimum $1,500 | Enable cap, minimum $2,000 |
|---|---:|---:|---:|---:|
| 73401 | -118.58 / -114.86 | -45.65 / -82.28 | +263.53 / +135.15 | +336.46 / +167.72 |
| 73402 | -82.98 / -92.81 | -20.65 / -90.56 | +207.29 / +92.65 | +269.62 / +94.91 |
| 73403 | +7.40 / -133.22 | +35.51 / -116.77 | +132.39 / +91.61 | +160.51 / +108.06 |
| 73404 | +11.29 / -102.27 | +54.54 / -83.06 | +152.53 / +104.33 | +195.78 / +123.53 |
| 73405 | +15.93 / -107.84 | +48.65 / -107.29 | +131.35 / +139.57 | +164.06 / +140.13 |
| 73406 | +43.19 / -141.98 | +99.00 / -108.26 | +95.44 / +171.02 | +151.25 / +204.74 |
| 73407 | -44.92 / -110.43 | -27.09 / -120.10 | +149.45 / +142.48 | +167.28 / +132.81 |
| Main mean | -24.10 / -114.77 | +20.62 / -101.19 | +161.71 / +125.26 | +206.42 / +138.84 |

## Stress and diagnostic scenarios

Each candidate cell shows mean cash / paired delta in dollars. Group means can hide failed eras. The history verdicts retain the bridge's individual tests.

| Group | Scenario | Incumbent | p1_0_m1500 | p1_0_m2000 | p1_1500_m1500 | p1_1500_m2000 |
|---|---|---:|---:|---:|---:|---:|
| Main | base | 4,937.09 | 17,059.11 / +12,122.02 | 17,035.01 / +12,097.92 | 17,220.82 / +12,283.73 | 17,241.44 / +12,304.34 |
| Main | half_edge | 409.04 | 4,319.25 / +3,910.20 | 4,204.47 / +3,795.43 | 4,444.51 / +4,035.46 | 4,343.32 / +3,934.27 |
| Main | all_in_3.30 | 4,013.79 | 14,602.77 / +10,588.98 | 14,533.73 / +10,519.94 | 14,792.27 / +10,778.48 | 14,763.73 / +10,749.94 |
| Main | track2_2tick | 4,401.28 | 15,324.58 / +10,923.29 | 15,270.51 / +10,869.23 | 15,510.84 / +11,109.56 | 15,510.86 / +11,109.57 |
| Main | track2_4tick | 3,750.21 | 13,399.12 / +9,648.92 | 13,320.40 / +9,570.20 | 13,606.84 / +9,856.63 | 13,572.86 / +9,822.65 |
| Main | list_223 | 4,635.09 | 16,662.52 / +12,027.43 | 16,637.96 / +12,002.87 | 16,824.71 / +12,189.62 | 16,844.83 / +12,209.74 |
| Main | measured_1 | 4,380.66 | 15,252.62 / +10,871.95 | 15,193.43 / +10,812.77 | 15,453.44 / +11,072.78 | 15,437.87 / +11,057.21 |
| Main | target_first | 4,937.09 | 17,059.11 / +12,122.02 | 17,035.01 / +12,097.92 | 17,220.82 / +12,283.73 | 17,241.44 / +12,304.34 |
| Strong | base | 6,328.97 | 22,974.11 / +16,645.14 | 23,077.28 / +16,748.31 | 23,021.57 / +16,692.60 | 23,184.96 / +16,855.99 |
| Strong | half_edge | 2,594.71 | 10,917.84 / +8,323.13 | 10,796.51 / +8,201.80 | 11,113.05 / +8,518.34 | 11,022.38 / +8,427.67 |
| Strong | all_in_3.30 | 6,158.63 | 21,973.11 / +15,814.48 | 22,044.40 / +15,885.76 | 22,046.76 / +15,888.12 | 22,169.24 / +16,010.61 |
| Strong | track2_2tick | 6,298.45 | 22,187.00 / +15,888.55 | 22,262.36 / +15,963.91 | 22,255.93 / +15,957.48 | 22,394.81 / +16,096.36 |
| Strong | track2_4tick | 6,201.03 | 21,052.73 / +14,851.71 | 21,110.13 / +14,909.11 | 21,150.76 / +14,949.73 | 21,259.03 / +15,058.01 |
| Strong | list_223 | 6,037.98 | 22,616.83 / +16,578.85 | 22,720.00 / +16,682.02 | 22,664.30 / +16,626.32 | 22,827.68 / +16,789.70 |
| Strong | measured_1 | 6,304.39 | 22,252.56 / +15,948.18 | 22,331.13 / +16,026.74 | 22,332.75 / +16,028.36 | 22,468.91 / +16,164.52 |
| Strong | target_first | 6,328.97 | 22,974.11 / +16,645.14 | 23,077.28 / +16,748.31 | 23,021.57 / +16,692.60 | 23,184.96 / +16,855.99 |
| Null | base | -1,130.39 | -1,954.46 / -824.07 | -1,963.51 / -833.12 | -1,941.65 / -811.26 | -1,951.01 / -820.62 |
| Null | half_edge | -1,136.03 | -1,975.44 / -839.41 | -1,983.77 / -847.74 | -1,963.07 / -827.04 | -1,971.45 / -835.42 |
| Null | all_in_3.30 | -1,167.58 | -2,094.18 / -926.60 | -2,096.32 / -928.74 | -2,089.60 / -922.02 | -2,092.23 / -924.65 |
| Null | track2_2tick | -1,163.95 | -2,082.93 / -918.98 | -2,085.87 / -921.92 | -2,076.05 / -912.10 | -2,080.57 / -916.61 |
| Null | track2_4tick | -1,175.32 | -2,124.15 / -948.82 | -2,125.64 / -950.32 | -2,122.30 / -946.98 | -2,124.38 / -949.05 |
| Null | list_223 | -1,377.41 | -2,584.06 / -1,206.65 | -2,593.40 / -1,216.00 | -2,570.95 / -1,193.54 | -2,580.65 / -1,203.24 |
| Null | measured_1 | -1,160.95 | -2,072.99 / -912.05 | -2,075.11 / -914.17 | -2,067.29 / -906.34 | -2,069.91 / -908.96 |
| Null | target_first | -1,130.39 | -1,954.46 / -824.07 | -1,963.51 / -833.12 | -1,941.65 / -811.26 | -1,951.01 / -820.62 |
