# Phase-1 LucidPro $50K Study Report: p1r2-slot03-boyarchenko-night-comp-s11

- **Lead arm:** `z000_capoff` -> **`KEEP`**
- **Mode:** `composite` | **Study counter:** `s=11` (`alpha_s=0.000757576`, `B=1320`)
- **Provenance:** `59bc355b35bde90b7af45f567537ddaddd480c1e` | **Dataset:** `unadj_dev+carried_0300ct_5 < 2026-08-01T00:00:00Z + nt_backadj+carried_0300ct_8 < 2026-08-01T00:00:00Z`
- **Live calibration (`execution_physics.v1`):** `UNCALIBRATED` (0 verified distinct v48+ fills)

## Decisions

- `z000_cap900`: **KEEP** ([vs_inc] era_2024_2026: worst-5% outlay rises; [vs_inc] era_2024_2026: fails the half_edge stress; [vs_inc] era_2024_2026: fails the all_in_3.30 stress; [vs_inc] era_2024_2026: fails the track2_2tick stress; [vs_inc] era_2024_2026: fails the track2_4tick stress; [vs_inc] era_2024_2026: fails the list_223 stress; [vs_zero] era_2024_2026: fails the half_edge stress)
- `z000_capoff`: **KEEP** ([vs_inc] era_2024_2026: worst-5% outlay rises; [vs_inc] era_2024_2026: fails the half_edge stress; [vs_inc] era_2024_2026: fails the all_in_3.30 stress; [vs_inc] era_2024_2026: fails the track2_2tick stress; [vs_inc] era_2024_2026: fails the track2_4tick stress; [vs_inc] era_2024_2026: fails the list_223 stress; [vs_zero] era_2024_2026: fails the half_edge stress)
- `z050_cap900`: **KEEP** ([vs_inc] era_2020_2023: fails the track2_4tick stress; [vs_inc] era_2024_2026: fails the half_edge stress; [vs_inc] era_2024_2026: fails the all_in_3.30 stress; [vs_inc] era_2024_2026: fails the track2_2tick stress; [vs_inc] era_2024_2026: fails the track2_4tick stress; [vs_inc] era_2024_2026: fails the list_223 stress; [vs_zero] era_2024_2026: fails the half_edge stress)
- `z050_capoff`: **KEEP** ([vs_inc] era_2020_2023: fails the track2_4tick stress; [vs_inc] era_2024_2026: fails the half_edge stress; [vs_inc] era_2024_2026: fails the all_in_3.30 stress; [vs_inc] era_2024_2026: fails the track2_2tick stress; [vs_inc] era_2024_2026: fails the track2_4tick stress; [vs_inc] era_2024_2026: fails the list_223 stress; [vs_zero] era_2024_2026: fails the half_edge stress)

## Effective Funded Policies

| Arm | Reserves (P1..P5) | Min Request | P1 Day Cap | Repeat Day Cap | Risk1 | Risk2 |
|---|---|---:|---:|---:|---:|---:|
| `incumbent_v9` | `[2000.0, 2000.0, 2000.0, 2000.0, 2000.0]` | $500.00 | $300.00 | $300.00 | 0.075 | 0.1 |
| `z000_cap900` | `[2000.0, 2000.0, 2000.0, 2000.0, 2000.0]` | $500.00 | $900.00 | $300.00 | 0.075 | 0.1 |
| `z000_capoff` | `[2000.0, 2000.0, 2000.0, 2000.0, 2000.0]` | $500.00 | off (0) | $300.00 | 0.075 | 0.1 |
| `z050_cap900` | `[2000.0, 2000.0, 2000.0, 2000.0, 2000.0]` | $500.00 | $900.00 | $300.00 | 0.075 | 0.1 |
| `z050_capoff` | `[2000.0, 2000.0, 2000.0, 2000.0, 2000.0]` | $500.00 | off (0) | $300.00 | 0.075 | 0.1 |

## Primary Base Summary (5-Slot LucidPro After-Tax Net Owner Payouts)

| Arm | Era | Block | Net/Yr | Net/Day | Delta vs Inc/Yr | Delta vs Inc/Day | p_adj vs Inc | Ruin | Worst 5% Outlay |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `z000_cap900` | era_2020_2023 | 21 | $2,767.91 | $10.98 | $+862.29 | $+3.42 | 0.428463 | 0.00% | $1,676.96 |
| `z000_capoff` | era_2020_2023 | 21 | $2,783.54 | $11.05 | $+877.92 | $+3.48 | 0.428463 | 0.00% | $1,702.03 |
| `z050_cap900` | era_2020_2023 | 21 | $2,414.40 | $9.58 | $+508.79 | $+2.02 | 0.428463 | 0.00% | $1,745.75 |
| `z050_capoff` | era_2020_2023 | 21 | $2,383.57 | $9.46 | $+477.95 | $+1.90 | 0.428463 | 0.00% | $1,685.93 |
| `z000_cap900` | era_2020_2023 | 63 | $2,830.85 | $11.23 | $+718.21 | $+2.85 | 0.484481 | 0.00% | $1,674.15 |
| `z000_capoff` | era_2020_2023 | 63 | $2,818.03 | $11.18 | $+705.39 | $+2.80 | 0.484481 | 0.00% | $1,727.86 |
| `z050_cap900` | era_2020_2023 | 63 | $2,315.28 | $9.19 | $+202.64 | $+0.80 | 0.494322 | 0.00% | $1,796.21 |
| `z050_capoff` | era_2020_2023 | 63 | $2,247.02 | $8.92 | $+134.38 | $+0.53 | 0.494322 | 0.00% | $1,761.23 |
| `z000_cap900` | era_2024_2026 | 21 | $2,013.72 | $7.99 | $-25.23 | $-0.10 | 0.666162 | 0.00% | $1,821.81 |
| `z000_capoff` | era_2024_2026 | 21 | $2,028.33 | $8.05 | $-10.61 | $-0.04 | 0.666162 | 0.00% | $1,835.83 |
| `z050_cap900` | era_2024_2026 | 21 | $1,924.37 | $7.64 | $-114.58 | $-0.45 | 0.666162 | 0.00% | $1,756.85 |
| `z050_capoff` | era_2024_2026 | 21 | $1,908.12 | $7.57 | $-130.82 | $-0.52 | 0.666162 | 0.00% | $1,775.76 |
| `z000_cap900` | era_2024_2026 | 63 | $1,919.28 | $7.62 | $-33.64 | $-0.13 | 0.645723 | 0.00% | $1,788.84 |
| `z000_capoff` | era_2024_2026 | 63 | $1,966.12 | $7.80 | $+13.19 | $+0.05 | 0.645723 | 0.00% | $1,833.03 |
| `z050_cap900` | era_2024_2026 | 63 | $1,706.85 | $6.77 | $-246.07 | $-0.98 | 0.645723 | 0.00% | $1,693.37 |
| `z050_capoff` | era_2024_2026 | 63 | $1,672.69 | $6.64 | $-280.24 | $-1.11 | 0.645723 | 0.00% | $1,688.87 |

Ledger head (`n_trials=113235`): `5d99385f0c8f8ded83bc38af58c97269d42cc0e8b1f11aed7553f1055f9aaaaf`
