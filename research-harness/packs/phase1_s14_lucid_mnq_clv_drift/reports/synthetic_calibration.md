# HOLD_SYNTHETIC · MNQ CLV on five synchronized LucidPro $50K DLL_OFF slots

Neither CLV arm cleared the two-era adjusted significance screen. All figures are synthetic. No real-bar trial was reserved or scored.

## Main · after-tax bank-settled owner cash

| Arm | Base $/yr | $/day | Δ stock | Δ policy | Half $/yr | Half Δ stock | Half Δ policy | Base worst 5% $ | Base p_ruin |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| incumbent_v9 | 2448.63 | 9.72 | +0.00 | -6764.26 | 143.21 | +0.00 | -2042.87 | 1810.58 | 3.472222222222222e-05 |
| policy_only | 9212.89 | 36.56 | +6764.26 | +0.00 | 2186.08 | +2042.87 | +0.00 | 2161.00 | 0.0 |
| clv_08 | 10771.20 | 42.74 | +8322.57 | +1558.32 | 2709.71 | +2566.50 | +523.64 | 2161.00 | 0.0 |
| clv_16 | 9952.34 | 39.49 | +7503.71 | +739.45 | 2475.99 | +2332.78 | +289.91 | 2161.00 | 0.0 |
| no_trade | 0.00 | 0.00 | -2448.63 | -9212.89 | 0.00 | -143.21 | -2186.08 | 0.00 | 0.0 |

Equal weight per era and history, 252 sessions per year. Stock is unmodified FastEval50K v48 + FastFunded50K v9. Policy is the synchronized no-event ablation. Deltas use paired paths before rounding. Tail outlay is the average of each cell’s highest 5% of opening wallet less minimum wallet.

Stock base was $2448.63 against the requested $1,900–$2,500. Half-edge was $143.21 against $90–$110, above the requested range. The first and second era half-edge stock means were $-471.48 and $757.90. The average conceals substantial regime differences. The same synthetic seeds informed stock trend calibration. These are sensitivity exercises, with no out-of-sample claim.

## Ablation and controls

| World | Arm | Base Δ stock | Base Δ policy | Half Δ stock | Half Δ policy | Economic wins | Approx. power | Screen passes |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Main | clv_08 | +8322.57 | +1558.32 | +2566.50 | +523.64 | 5/12 | 0/12 | 0/12 |
| Main | clv_16 | +7503.71 | +739.45 | +2332.78 | +289.91 | 5/12 | 0/12 | 0/12 |
| Strong | clv_08 | +12623.19 | +5273.60 | +4466.16 | +2233.82 | 10/12 | 0/12 | 0/12 |
| Strong | clv_16 | +9700.49 | +2350.91 | +3218.01 | +985.67 | 9/12 | 0/12 | 0/12 |
| Null | clv_08 | -751.62 | -2.84 | -810.95 | -20.29 | 0/12 | 0/12 | 0/12 |
| Null | clv_16 | -770.10 | -21.33 | -811.93 | -21.27 | 0/12 | 0/12 | 0/12 |
| SleeveNull | clv_08 | +6152.10 | -346.04 | +1755.35 | -202.72 | 0/12 | 0/12 | 0/12 |
| SleeveNull | clv_16 | +6473.30 | -24.83 | +1915.85 | -42.21 | 2/12 | 0/12 | 0/12 |

Economic wins require strictly positive cash and both deltas with exact zero ruin in each era under both base and half_edge. Power counts paired Romano–Wolf stepdown passes versus stock and zero over the entire three-arm family in both eras and both base block lengths, with positive simultaneous lower bounds and $250 minimum gain. The screen also checks target-first, neighboring gains, base outlay and mandatory stresses. A SleeveNull screen pass would veto admission. A positive point estimate alone can occur even in SleeveNull.

## Main stress results in dollars per year

| Scenario | Stock | Policy only | CLV 0.08 | CLV 0.16 |
|---|---:|---:|---:|---:|
| base | 2448.63 | 9212.89 | 10771.20 | 9952.34 |
| half_edge | 143.21 | 2186.08 | 2709.71 | 2475.99 |
| all_in_3.30 | 1374.14 | 5864.87 | 7141.16 | 6512.93 |
| track2_2tick | 1699.39 | 6767.77 | 8091.26 | 7442.49 |
| track2_4tick | 1046.10 | 4658.00 | 5694.99 | 5211.60 |
| list_223 | 2126.58 | 8748.38 | 10317.36 | 9493.49 |
| measured_1 | 1697.43 | 6904.66 | 8365.66 | 7610.91 |
| target_first | 2448.63 | 9212.89 | 10771.20 | 9952.34 |

Maximum observed sleeve p_ruin across all cells was 0.0. The list_223 worst-5% outlay reached $2,830.00, exceeding the $2,500 base limit. The bridge tests outlay on base and checks stressed cash and relative gains. Each Main sleeve passed all five mandatory cash stresses in both eras in 9 of 12 histories.

## Payout frequency and dispersion

Each value averages the per-history, per-era estimates. A payout is an approval. Only settled cash enters annual profit.

| Arm | Base zero approvals | Base annual SD | Half zero approvals | Half annual SD | Half Δ policy era 1 | Half Δ policy era 2 |
|---|---:|---:|---:|---:|---:|---:|
| policy_only | 51.41% | 13177.37 | 75.66% | 8322.94 | +0.00 | +0.00 |
| clv_08 | 47.44% | 13806.15 | 73.60% | 8797.51 | +290.47 | +756.80 |
| clv_16 | 49.43% | 13496.70 | 74.52% | 8629.99 | +190.87 | +388.96 |

The broader CLV threshold reduced the probability of a year without approvals, but increased annual cash dispersion. Nearly three quarters of its half-edge paths still received no payout. In SleeveNull, policy gains over stock persisted even while both sleeve increments turned negative. The narrower rule achieved economic wins by chance in two control histories.

## Method and limitations

* Friction version 4. Each seed 50290–50301 generates 180 warmup sessions, then 900 and 668 scored sessions. Common innovations pair worlds within each independent history. One-minute synthetic OHLCV uses a U-shaped volatility profile, clustered daily scales, higher second-era volatility, quarter-point rounding and occasional short sessions. Levels reset per day. Calendar dates are labels.
* Main uses latent opening and midday trend shocks scaled by 0.064 then 0.075. The post-decision mean response is 0.032 times minute volatility times opening direction times aligned CLV strength clipped to [0,1] at 0.15. Strong raises only this coefficient to 0.090. SleeveNull sets it to zero while retaining Main trend shocks. Null removes both. Independent shocks apply in the sleeve windows under both controls. Changing the price path can also change later incumbent signals and yardsticks.
* Bridge price_phase1_tape supplies evaluation and funded execution, including causal half-edge shifts and the measured_1 proxy. Stock uses simulate_fleet_batch. Synchronized slots are identical, so sync_batch reuses the harness evaluation and funded day kernels once per cohort and settles five shares. In a separate 108,000-path parity benchmark the largest cash discrepancy was below $0.00000001. Each synchronized batch also checks its first 32 paths against the public simulator.
* **Approximate stride-21 power.** B=6000 full circular era redraws, seed 20261222. Each redraw scores one rotating 252-session start on the stride-21 grid (43 or 32 eligible starts), shared across arms. Base uses L=21 and 63, other scenarios L=21. This runtime compromise adds variance relative to averaging every start per redraw. P-values and power here cannot certify full bridge significance. Stage 2 uses all starts, both feeds and host-assigned study number. Planning s=13 gives α=0.0005494505494505495.
* Completed 48 tapes across four worlds. The first Main run including compilation took 28.68 s. The four-world run took approximately 308.3 s with SleeveNull processed concurrently. Machine-readable files include full-precision means, deltas, dispersion, payout failures and tail risks in metrics.csv and metrics.json, with per-history per-era results in histories.jsonl.
* Reproduce with `python3 -B calibrate.py` then `python3 -B summarize.py`. Run `python3 -B -m unittest -v test_synthetic` for the causality, execution and two-feed bridge checks. The public integration fixture uses a temporary ledger and deliberately small B to exercise the complete API.
