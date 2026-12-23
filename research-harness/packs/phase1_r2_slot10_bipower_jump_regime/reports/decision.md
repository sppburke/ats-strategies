# Phase-1 LucidPro $50K Study Report: phase1_r2_slot10_bipower_jump_regime-s12

- **Lead arm:** `rj311_ret050` -> **`KEEP`**
- **Mode:** `composite` | **Study counter:** `s=12` (`alpha_s=0.000641026`, `B=1560`)
- **Provenance:** `68df8053c45663c9f6c54aa0b9fd3c8927121eee` | **Dataset:** `unadj_dev < 2026-08-01T00:00:00Z + nt_backadj < 2026-08-01T00:00:00Z`
- **Live calibration (`execution_physics.v1`):** `UNCALIBRATED` (0 verified distinct v48+ fills)

## Decisions

- `rj234_ret050`: **KEEP** ([vs_inc] era_2020_2023: fails the all_in_3.30 stress; [vs_inc] era_2020_2023: fails the track2_4tick stress; [vs_inc] era_2024_2026: P(ruin) rises; [vs_inc] era_2024_2026: worst-5% outlay rises; [vs_inc] era_2024_2026: fails the half_edge stress; [vs_inc] era_2024_2026: fails the all_in_3.30 stress; [vs_inc] era_2024_2026: fails the track2_2tick stress; [vs_inc] era_2024_2026: fails the track2_4tick stress; [vs_inc] era_2024_2026: fails the list_223 stress; [vs_zero] era_2024_2026: fails the half_edge stress)
- `rj234_ret100`: **KEEP** ([vs_inc] era_2024_2026: worst-5% outlay rises; [vs_inc] era_2024_2026: fails the half_edge stress; [vs_inc] era_2024_2026: fails the all_in_3.30 stress; [vs_inc] era_2024_2026: fails the track2_2tick stress; [vs_inc] era_2024_2026: fails the track2_4tick stress; [vs_inc] era_2024_2026: fails the list_223 stress; [vs_zero] era_2024_2026: fails the half_edge stress; [vs_zero] era_2024_2026: fails the track2_4tick stress)
- `rj311_ret050`: **KEEP** ([vs_inc] era_2024_2026: worst-5% outlay rises; [vs_inc] era_2024_2026: fails the half_edge stress; [vs_inc] era_2024_2026: fails the all_in_3.30 stress; [vs_inc] era_2024_2026: fails the track2_2tick stress; [vs_inc] era_2024_2026: fails the track2_4tick stress; [vs_inc] era_2024_2026: fails the list_223 stress; [vs_zero] era_2024_2026: fails the half_edge stress)
- `rj311_ret100`: **KEEP** ([vs_inc] era_2024_2026 L=63: 90% CI ends below delta_min; [vs_inc] era_2024_2026: worst-5% outlay rises; [vs_inc] era_2024_2026: fails the half_edge stress; [vs_inc] era_2024_2026: fails the all_in_3.30 stress; [vs_inc] era_2024_2026: fails the track2_2tick stress; [vs_inc] era_2024_2026: fails the track2_4tick stress; [vs_inc] era_2024_2026: fails the list_223 stress; [vs_zero] era_2024_2026: fails the half_edge stress; [vs_zero] era_2024_2026: fails the track2_4tick stress)

## Effective Funded Policies

| Arm | Reserves (P1..P5) | Min Request | P1 Day Cap | Repeat Day Cap | Risk1 | Risk2 |
|---|---|---:|---:|---:|---:|---:|
| `incumbent_v9` | `[2000.0, 2000.0, 2000.0, 2000.0, 2000.0]` | $500.00 | $300.00 | $300.00 | 0.075 | 0.1 |
| `rj234_ret050` | `[2000.0, 2000.0, 2000.0, 2000.0, 2000.0]` | $500.00 | off (0) | $300.00 | 0.075 | 0.1 |
| `rj234_ret100` | `[2000.0, 2000.0, 2000.0, 2000.0, 2000.0]` | $500.00 | off (0) | $300.00 | 0.075 | 0.1 |
| `rj311_ret050` | `[2000.0, 2000.0, 2000.0, 2000.0, 2000.0]` | $500.00 | off (0) | $300.00 | 0.075 | 0.1 |
| `rj311_ret100` | `[2000.0, 2000.0, 2000.0, 2000.0, 2000.0]` | $500.00 | off (0) | $300.00 | 0.075 | 0.1 |

## Primary Base Summary (5-Slot LucidPro After-Tax Net Owner Payouts)

| Arm | Era | Block | Net/Yr | Net/Day | Delta vs Inc/Yr | Delta vs Inc/Day | p_adj vs Inc | Ruin | Worst 5% Outlay |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `rj234_ret050` | era_2020_2023 | 21 | $2,296.69 | $9.11 | $+387.95 | $+1.54 | 0.484946 | 0.00% | $1,728.55 |
| `rj234_ret100` | era_2020_2023 | 21 | $2,543.52 | $10.09 | $+634.78 | $+2.52 | 0.484946 | 0.00% | $1,684.94 |
| `rj311_ret050` | era_2020_2023 | 21 | $2,363.90 | $9.38 | $+455.16 | $+1.81 | 0.484946 | 0.00% | $1,710.31 |
| `rj311_ret100` | era_2020_2023 | 21 | $2,764.46 | $10.97 | $+855.72 | $+3.40 | 0.461243 | 0.00% | $1,655.01 |
| `rj234_ret050` | era_2020_2023 | 63 | $2,272.67 | $9.02 | $+185.83 | $+0.74 | 0.549007 | 0.02% | $1,651.60 |
| `rj234_ret100` | era_2020_2023 | 63 | $2,491.97 | $9.89 | $+405.13 | $+1.61 | 0.549007 | 0.00% | $1,594.02 |
| `rj311_ret050` | era_2020_2023 | 63 | $2,423.57 | $9.62 | $+336.73 | $+1.34 | 0.549007 | 0.02% | $1,592.46 |
| `rj311_ret100` | era_2020_2023 | 63 | $2,822.04 | $11.20 | $+735.20 | $+2.92 | 0.499039 | 0.00% | $1,558.38 |
| `rj234_ret050` | era_2024_2026 | 21 | $1,829.78 | $7.26 | $-194.35 | $-0.77 | 0.775144 | 0.02% | $1,882.26 |
| `rj234_ret100` | era_2024_2026 | 21 | $1,091.80 | $4.33 | $-932.33 | $-3.70 | 0.789878 | 0.00% | $1,881.99 |
| `rj311_ret050` | era_2024_2026 | 21 | $2,024.50 | $8.03 | $+0.37 | $+0.00 | 0.775144 | 0.00% | $1,868.22 |
| `rj311_ret100` | era_2024_2026 | 21 | $1,425.71 | $5.66 | $-598.42 | $-2.37 | 0.789878 | 0.00% | $1,920.94 |
| `rj234_ret050` | era_2024_2026 | 63 | $1,651.44 | $6.55 | $-320.33 | $-1.27 | 0.809737 | 0.00% | $1,865.06 |
| `rj234_ret100` | era_2024_2026 | 63 | $828.89 | $3.29 | $-1,142.88 | $-4.54 | 0.873799 | 0.02% | $1,816.45 |
| `rj311_ret050` | era_2024_2026 | 63 | $1,871.74 | $7.43 | $-100.03 | $-0.40 | 0.805894 | 0.00% | $1,897.54 |
| `rj311_ret100` | era_2024_2026 | 63 | $879.52 | $3.49 | $-1,092.24 | $-4.33 | 0.873799 | 0.00% | $2,205.08 |

Ledger head (`n_trials=113235`): `e15d852658ee962c86a2f5a2572b18691d137c2bbf578c46bf0350e9ade75388`
