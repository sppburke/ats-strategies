# Phase-1 LucidPro $50K Study Report: phase1_s16_lucid_mnq_powerhour_tsmom

- **Lead arm:** `policy_only` -> **`INSUFFICIENT_EVIDENCE`**
- **Mode:** `composite` | **Eval mode:** `incumbent_v48` | **Study counter:** `s=17` (`alpha_s=0.000326797`, `B=6000`, `horizon=252`, `stride=21`, `outlay_budget=$2,500.00`)
- **Provenance:** `ff1e4bf6c10d7033cc15f2e255454deb660f8dd5` | **Dataset:** `unadj_dev < 2026-08-01T00:00:00Z + nt_backadj < 2026-08-01T00:00:00Z`
- **Live calibration (`execution_physics.v1`):** `UNCALIBRATED` (0 verified distinct v48+ fills; slots[VBreak2=0(insuff), VORB=0(insuff)] sizes[1-5=0(insuff), 20-40=0(insuff), 6-19=0(insuff)])

## Decisions

- `policy_only`: **INSUFFICIENT_EVIDENCE** ([vs_inc] era_2024_2026 L=21: gain is below delta_min or not significant; [vs_inc] era_2024_2026 L=63: gain is below delta_min or not significant; [vs_zero] era_2024_2026 L=21: gain is below delta_min or not significant; [vs_zero] era_2024_2026 L=63: gain is below delta_min or not significant; era_2020_2023 L=21: p_adj_vs_inc=0.0523246 > alpha_s=0.000326797; era_2020_2023 L=21: p_adj_vs_zero=0.0463256 > alpha_s=0.000326797; era_2020_2023 L=63: p_adj_vs_inc=0.0478254 > alpha_s=0.000326797; era_2020_2023 L=63: p_adj_vs_zero=0.0441593 > alpha_s=0.000326797; era_2024_2026 L=21: p_adj_vs_inc=0.136311 > alpha_s=0.000326797; era_2024_2026 L=21: p_adj_vs_zero=0.113814 > alpha_s=0.000326797; era_2024_2026 L=63: p_adj_vs_inc=0.15964 > alpha_s=0.000326797; era_2024_2026 L=63: p_adj_vs_zero=0.128645 > alpha_s=0.000326797)
- `pm_z06`: **KEEP** ([vs_inc] era_2024_2026: fails the half_edge stress; [vs_inc] era_2024_2026: fails the all_in_3.30 stress; [vs_inc] era_2024_2026: fails the track2_2tick stress; [vs_inc] era_2024_2026: fails the track2_4tick stress; [vs_zero] era_2024_2026: fails the half_edge stress; [vs_zero] era_2024_2026: fails the track2_4tick stress)
- `pm_z10`: **KEEP** ([vs_inc] era_2024_2026: fails the half_edge stress; [vs_inc] era_2024_2026: fails the all_in_3.30 stress; [vs_inc] era_2024_2026: fails the track2_4tick stress; [vs_zero] era_2024_2026: fails the half_edge stress; [vs_zero] era_2024_2026: fails the track2_4tick stress)

## Effective Funded Policies

| Arm | Reserves (P1..P5) | Min Request | P1 Day Cap | Repeat Day Cap | Risk1 | Risk2 |
|---|---|---:|---:|---:|---:|---:|
| `incumbent_v9` | `[2000.0, 2000.0, 2000.0, 2000.0, 2000.0]` | $500.00 | $300.00 | $300.00 | 0.075 | 0.1 |
| `policy_only` | `[2000.0, 2000.0, 2000.0, 2000.0, 0.0]` | $1,500.00 | $1,500.00 | $950.00 | 0.075 | 0.125 |
| `pm_z06` | `[2000.0, 2000.0, 2000.0, 2000.0, 0.0]` | $1,500.00 | $1,500.00 | $950.00 | 0.075 | 0.125 |
| `pm_z10` | `[2000.0, 2000.0, 2000.0, 2000.0, 0.0]` | $1,500.00 | $1,500.00 | $950.00 | 0.075 | 0.125 |

## Effective Fleet Coordination

| Arm | Canary Gate | Stagger | Rebuy Cooldown | Freeze Fails | Freeze Sessions | Stop Fails | Sync Law3 Pause |
|---|---|---:|---:|---:|---:|---:|---:|
| `incumbent_v9` | `True` | 3 | 3 | 2 | 5 | 3 | 10 |
| `policy_only` | `False` | 0 | 126 | 2 | 5 | 3 | 10 |
| `pm_z06` | `False` | 0 | 126 | 2 | 5 | 3 | 10 |
| `pm_z10` | `False` | 0 | 126 | 2 | 5 | 3 | 10 |

## Primary Base Summary (5-Slot LucidPro After-Tax Net Owner Payouts)

| Arm | Era | Block | Net/Yr | Net/Day | Delta vs Inc/Yr | Delta vs Inc/Day | p_adj vs Inc | Ruin | Worst 5% Outlay |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `policy_only` | era_2020_2023 | 21 | $7,841.94 | $31.12 | $+5,855.93 | $+23.24 | 0.0523246 | 0.00% | $2,161.00 |
| `pm_z06` | era_2020_2023 | 21 | $5,604.55 | $22.24 | $+3,618.55 | $+14.36 | 0.125979 | 0.00% | $2,161.00 |
| `pm_z10` | era_2020_2023 | 21 | $5,898.49 | $23.41 | $+3,912.48 | $+15.53 | 0.125979 | 0.00% | $2,161.00 |
| `policy_only` | era_2020_2023 | 63 | $7,962.99 | $31.60 | $+5,904.20 | $+23.43 | 0.0478254 | 0.00% | $2,161.00 |
| `pm_z06` | era_2020_2023 | 63 | $5,706.82 | $22.65 | $+3,648.03 | $+14.48 | 0.146309 | 0.00% | $2,161.00 |
| `pm_z10` | era_2020_2023 | 63 | $5,818.66 | $23.09 | $+3,759.87 | $+14.92 | 0.146309 | 0.00% | $2,161.00 |
| `policy_only` | era_2024_2026 | 21 | $7,712.35 | $30.60 | $+5,729.48 | $+22.74 | 0.136311 | 0.00% | $2,161.00 |
| `pm_z06` | era_2024_2026 | 21 | $3,504.46 | $13.91 | $+1,521.60 | $+6.04 | 0.281786 | 0.00% | $2,161.00 |
| `pm_z10` | era_2024_2026 | 21 | $4,132.13 | $16.40 | $+2,149.27 | $+8.53 | 0.281786 | 0.00% | $2,161.00 |
| `policy_only` | era_2024_2026 | 63 | $7,075.04 | $28.08 | $+5,140.67 | $+20.40 | 0.15964 | 0.00% | $2,161.00 |
| `pm_z06` | era_2024_2026 | 63 | $1,958.97 | $7.77 | $+24.59 | $+0.10 | 0.413098 | 0.00% | $2,161.00 |
| `pm_z10` | era_2024_2026 | 63 | $2,599.36 | $10.31 | $+664.99 | $+2.64 | 0.413098 | 0.00% | $2,161.00 |

## Measured Archive Slippage Summary (`measured_1`, Jan–May 2026 pre-holdout archive; non-VORB generic sleeves use VBreak2 intraday proxy)

Diagnostic 1-micro archive slippage at `main_block` (VORB `6.85 / 0.57 / 0.00`, VBreak2 & generic proxy `1.71 / 2.73 / 0.22` entry/timed/stop ticks, `$1.00` RT fee; 5-month quote window, constant means, L1 depth extrapolation, does not establish live Gate D calibration).

| Arm | Era | Block | Net/Yr | Net/Day | Delta vs Inc/Yr | Delta vs Inc/Day | p_adj vs Inc | Ruin | Worst 5% Outlay |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `policy_only` | era_2020_2023 | 21 | $5,275.41 | $20.93 | $+4,170.02 | $+16.55 | 0.120313 | 0.00% | $2,161.00 |
| `pm_z06` | era_2020_2023 | 21 | $2,859.96 | $11.35 | $+1,754.58 | $+6.96 | 0.230962 | 0.00% | $2,161.00 |
| `pm_z10` | era_2020_2023 | 21 | $3,217.82 | $12.77 | $+2,112.43 | $+8.38 | 0.230962 | 0.00% | $2,161.00 |
| `policy_only` | era_2024_2026 | 21 | $5,430.72 | $21.55 | $+4,004.55 | $+15.89 | 0.206632 | 0.00% | $2,161.00 |
| `pm_z06` | era_2024_2026 | 21 | $1,379.07 | $5.47 | $-47.10 | $-0.19 | 0.418764 | 0.00% | $2,161.00 |
| `pm_z10` | era_2024_2026 | 21 | $1,790.78 | $7.11 | $+364.60 | $+1.45 | 0.418764 | 0.00% | $2,161.00 |

Ledger head (`n_trials=113237`): `a300e7db38bd9600c2783fe1becb4118c514c5c0c5f41656ce772d4a82f68d76`
