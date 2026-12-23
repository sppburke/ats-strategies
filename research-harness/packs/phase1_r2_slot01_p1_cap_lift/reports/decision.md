# Phase-1 LucidPro $50K Study Report: phase1_r2_slot01_p1_cap_lift-s10

- **Lead arm:** `p1cap_0900` -> **`KEEP`**
- **Mode:** `composite` | **Study counter:** `s=10` (`alpha_s=0.000909091`, `B=1100`)
- **Provenance:** `ce897b8ad3dc433229dff07b104a5c4f1b9bf48d` | **Dataset:** `unadj_dev < 2026-08-01T00:00:00Z + nt_backadj < 2026-08-01T00:00:00Z`
- **Live calibration (`execution_physics.v1`):** `UNCALIBRATED` (0 verified distinct v48+ fills)

## Decisions

- `p1cap_0600`: **KEEP** ([vs_inc] era_2024_2026: fails the half_edge stress; [vs_inc] era_2024_2026: fails the all_in_3.30 stress; [vs_inc] era_2024_2026: fails the track2_2tick stress; [vs_inc] era_2024_2026: fails the track2_4tick stress; [vs_zero] era_2024_2026: fails the half_edge stress)
- `p1cap_0900`: **KEEP** ([vs_inc] era_2024_2026: fails the half_edge stress; [vs_inc] era_2024_2026: fails the all_in_3.30 stress; [vs_inc] era_2024_2026: fails the track2_2tick stress; [vs_inc] era_2024_2026: fails the track2_4tick stress; [vs_zero] era_2024_2026: fails the half_edge stress)
- `p1cap_1200`: **KEEP** ([vs_inc] era_2020_2023: P(ruin) rises; [vs_inc] era_2024_2026: fails the half_edge stress; [vs_inc] era_2024_2026: fails the all_in_3.30 stress; [vs_inc] era_2024_2026: fails the track2_2tick stress; [vs_inc] era_2024_2026: fails the track2_4tick stress; [vs_zero] era_2024_2026: fails the half_edge stress)
- `p1cap_off`: **KEEP** ([vs_inc] era_2020_2023: P(ruin) rises; [vs_inc] era_2024_2026: fails the half_edge stress; [vs_inc] era_2024_2026: fails the all_in_3.30 stress; [vs_inc] era_2024_2026: fails the track2_2tick stress; [vs_inc] era_2024_2026: fails the track2_4tick stress; [vs_zero] era_2024_2026: fails the half_edge stress)

## Effective Funded Policies

| Arm | Reserves (P1..P5) | Min Request | P1 Day Cap | Repeat Day Cap | Risk1 | Risk2 |
|---|---|---:|---:|---:|---:|---:|
| `incumbent_v9` | `[2000.0, 2000.0, 2000.0, 2000.0, 2000.0]` | $500.00 | $300.00 | $300.00 | 0.075 | 0.1 |
| `p1cap_0600` | `[2000.0, 2000.0, 2000.0, 2000.0, 2000.0]` | $500.00 | $600.00 | $300.00 | 0.075 | 0.1 |
| `p1cap_0900` | `[2000.0, 2000.0, 2000.0, 2000.0, 2000.0]` | $500.00 | $900.00 | $300.00 | 0.075 | 0.1 |
| `p1cap_1200` | `[2000.0, 2000.0, 2000.0, 2000.0, 2000.0]` | $500.00 | $1,200.00 | $300.00 | 0.075 | 0.1 |
| `p1cap_off` | `[2000.0, 2000.0, 2000.0, 2000.0, 2000.0]` | $500.00 | off (0) | $300.00 | 0.075 | 0.1 |

## Primary Base Summary (5-Slot LucidPro After-Tax Net Owner Payouts)

| Arm | Era | Block | Net/Yr | Net/Day | Delta vs Inc/Yr | Delta vs Inc/Day | p_adj vs Inc | Ruin | Worst 5% Outlay |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `p1cap_0600` | era_2020_2023 | 21 | $2,281.43 | $9.05 | $+371.15 | $+1.47 | 0.427793 | 0.00% | $1,733.28 |
| `p1cap_0900` | era_2020_2023 | 21 | $2,275.27 | $9.03 | $+364.99 | $+1.45 | 0.427793 | 0.00% | $1,742.30 |
| `p1cap_1200` | era_2020_2023 | 21 | $2,292.39 | $9.10 | $+382.11 | $+1.52 | 0.427793 | 0.02% | $1,725.62 |
| `p1cap_off` | era_2020_2023 | 21 | $2,257.42 | $8.96 | $+347.14 | $+1.38 | 0.427793 | 0.02% | $1,730.32 |
| `p1cap_0600` | era_2020_2023 | 63 | $2,473.10 | $9.81 | $+326.17 | $+1.29 | 0.469573 | 0.00% | $1,635.40 |
| `p1cap_0900` | era_2020_2023 | 63 | $2,455.05 | $9.74 | $+308.12 | $+1.22 | 0.469573 | 0.00% | $1,572.96 |
| `p1cap_1200` | era_2020_2023 | 63 | $2,449.68 | $9.72 | $+302.75 | $+1.20 | 0.469573 | 0.00% | $1,621.92 |
| `p1cap_off` | era_2020_2023 | 63 | $2,412.34 | $9.57 | $+265.41 | $+1.05 | 0.469573 | 0.00% | $1,607.17 |
| `p1cap_0600` | era_2024_2026 | 21 | $2,063.32 | $8.19 | $+18.68 | $+0.07 | 0.555858 | 0.00% | $1,749.41 |
| `p1cap_0900` | era_2024_2026 | 21 | $2,183.33 | $8.66 | $+138.69 | $+0.55 | 0.555858 | 0.00% | $1,787.07 |
| `p1cap_1200` | era_2024_2026 | 21 | $2,171.64 | $8.62 | $+127.00 | $+0.50 | 0.555858 | 0.00% | $1,756.79 |
| `p1cap_off` | era_2024_2026 | 21 | $2,152.34 | $8.54 | $+107.70 | $+0.43 | 0.555858 | 0.00% | $1,773.09 |
| `p1cap_0600` | era_2024_2026 | 63 | $1,848.44 | $7.34 | $-109.48 | $-0.43 | 0.68574 | 0.00% | $1,758.86 |
| `p1cap_0900` | era_2024_2026 | 63 | $1,873.80 | $7.44 | $-84.11 | $-0.33 | 0.68574 | 0.00% | $1,754.08 |
| `p1cap_1200` | era_2024_2026 | 63 | $1,905.76 | $7.56 | $-52.16 | $-0.21 | 0.676658 | 0.00% | $1,814.06 |
| `p1cap_off` | era_2024_2026 | 63 | $1,870.22 | $7.42 | $-87.70 | $-0.35 | 0.68574 | 0.00% | $1,850.00 |

Ledger head (`n_trials=113235`): `ae4a91851e9bd279989b503c498772909b72a822da04aee0988609815778ef87`
