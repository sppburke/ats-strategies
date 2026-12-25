# Phase-1 LucidPro $50K Study Report: a17_ib60_narrow_range_nr4

- **Lead arm:** `policy_only` -> **`INSUFFICIENT_EVIDENCE`**
- **Mode:** `composite` | **Eval mode:** `same` | **Study counter:** `s=15` (`alpha_s=0.000416667`, `B=6000`, `horizon=252`, `stride=21`, `outlay_budget=$2,500.00`)
- **Provenance:** `6d323a9b83335cc348bc039963770163de44d3cf` | **Dataset:** `unadj_dev < 2026-08-01T00:00:00Z + nt_backadj < 2026-08-01T00:00:00Z`
- **Live calibration (`execution_physics.v1`):** `UNCALIBRATED` (0 verified distinct v48+ fills; slots[VBreak2=0(insuff), VORB=0(insuff)] sizes[1-5=0(insuff), 20-40=0(insuff), 6-19=0(insuff)])

## Decisions

- `policy_only`: **INSUFFICIENT_EVIDENCE** ([vs_inc] era_2024_2026 L=21: gain is below delta_min or not significant; [vs_inc] era_2024_2026 L=63: gain is below delta_min or not significant; [vs_zero] era_2024_2026 L=21: gain is below delta_min or not significant; [vs_zero] era_2024_2026 L=63: gain is below delta_min or not significant; era_2020_2023 L=21: p_adj_vs_inc=0.043826 > alpha_s=0.000416667; era_2020_2023 L=21: p_adj_vs_zero=0.0391601 > alpha_s=0.000416667; era_2020_2023 L=63: p_adj_vs_inc=0.0373271 > alpha_s=0.000416667; era_2020_2023 L=63: p_adj_vs_zero=0.0326612 > alpha_s=0.000416667; era_2024_2026 L=21: p_adj_vs_inc=0.121313 > alpha_s=0.000416667; era_2024_2026 L=21: p_adj_vs_zero=0.10115 > alpha_s=0.000416667; era_2024_2026 L=63: p_adj_vs_inc=0.130478 > alpha_s=0.000416667; era_2024_2026 L=63: p_adj_vs_zero=0.108815 > alpha_s=0.000416667)
- `q40`: **INSUFFICIENT_EVIDENCE** ([vs_inc] era_2024_2026 L=21: gain is below delta_min or not significant; [vs_inc] era_2024_2026 L=63: gain is below delta_min or not significant; [vs_zero] era_2024_2026 L=21: gain is below delta_min or not significant; [vs_zero] era_2024_2026 L=63: gain is below delta_min or not significant; era_2020_2023 L=21: p_adj_vs_inc=0.0394934 > alpha_s=0.000416667; era_2020_2023 L=21: p_adj_vs_zero=0.0336611 > alpha_s=0.000416667; era_2020_2023 L=63: p_adj_vs_inc=0.0321613 > alpha_s=0.000416667; era_2020_2023 L=63: p_adj_vs_zero=0.0293284 > alpha_s=0.000416667; era_2024_2026 L=21: p_adj_vs_inc=0.134478 > alpha_s=0.000416667; era_2024_2026 L=21: p_adj_vs_zero=0.108649 > alpha_s=0.000416667; era_2024_2026 L=63: p_adj_vs_inc=0.173638 > alpha_s=0.000416667; era_2024_2026 L=63: p_adj_vs_zero=0.126146 > alpha_s=0.000416667)
- `nr4`: **INSUFFICIENT_EVIDENCE** ([vs_inc] era_2024_2026 L=21: gain is below delta_min or not significant; [vs_inc] era_2024_2026 L=63: gain is below delta_min or not significant; [vs_zero] era_2024_2026 L=21: gain is below delta_min or not significant; [vs_zero] era_2024_2026 L=63: gain is below delta_min or not significant; era_2020_2023 L=21: p_adj_vs_inc=0.043826 > alpha_s=0.000416667; era_2020_2023 L=21: p_adj_vs_zero=0.0391601 > alpha_s=0.000416667; era_2020_2023 L=63: p_adj_vs_inc=0.0373271 > alpha_s=0.000416667; era_2020_2023 L=63: p_adj_vs_zero=0.0326612 > alpha_s=0.000416667; era_2024_2026 L=21: p_adj_vs_inc=0.133644 > alpha_s=0.000416667; era_2024_2026 L=21: p_adj_vs_zero=0.108649 > alpha_s=0.000416667; era_2024_2026 L=63: p_adj_vs_inc=0.168472 > alpha_s=0.000416667; era_2024_2026 L=63: p_adj_vs_zero=0.125479 > alpha_s=0.000416667)
- `nr7`: **INSUFFICIENT_EVIDENCE** ([vs_inc] era_2024_2026 L=21: gain is below delta_min or not significant; [vs_inc] era_2024_2026 L=63: gain is below delta_min or not significant; [vs_zero] era_2024_2026 L=21: gain is below delta_min or not significant; [vs_zero] era_2024_2026 L=63: gain is below delta_min or not significant; era_2020_2023 L=21: p_adj_vs_inc=0.043826 > alpha_s=0.000416667; era_2020_2023 L=21: p_adj_vs_zero=0.0391601 > alpha_s=0.000416667; era_2020_2023 L=63: p_adj_vs_inc=0.0373271 > alpha_s=0.000416667; era_2020_2023 L=63: p_adj_vs_zero=0.0326612 > alpha_s=0.000416667; era_2024_2026 L=21: p_adj_vs_inc=0.133644 > alpha_s=0.000416667; era_2024_2026 L=21: p_adj_vs_zero=0.108649 > alpha_s=0.000416667; era_2024_2026 L=63: p_adj_vs_inc=0.163306 > alpha_s=0.000416667; era_2024_2026 L=63: p_adj_vs_zero=0.12298 > alpha_s=0.000416667)

## Effective Funded Policies

| Arm | Reserves (P1..P5) | Min Request | P1 Day Cap | Repeat Day Cap | Risk1 | Risk2 |
|---|---|---:|---:|---:|---:|---:|
| `incumbent_v9` | `[2000.0, 2000.0, 2000.0, 2000.0, 2000.0]` | $500.00 | $300.00 | $300.00 | 0.075 | 0.1 |
| `policy_only` | `[2000.0, 2000.0, 2000.0, 2000.0, 0.0]` | $2,000.00 | $1,500.00 | $950.00 | 0.075 | 0.125 |
| `q40` | `[2000.0, 2000.0, 2000.0, 2000.0, 0.0]` | $2,000.00 | $1,500.00 | $950.00 | 0.075 | 0.125 |
| `nr4` | `[2000.0, 2000.0, 2000.0, 2000.0, 0.0]` | $2,000.00 | $1,500.00 | $950.00 | 0.075 | 0.125 |
| `nr7` | `[2000.0, 2000.0, 2000.0, 2000.0, 0.0]` | $2,000.00 | $1,500.00 | $950.00 | 0.075 | 0.125 |

## Effective Fleet Coordination

| Arm | Canary Gate | Stagger | Rebuy Cooldown | Freeze Fails | Freeze Sessions | Stop Fails | Sync Law3 Pause |
|---|---|---:|---:|---:|---:|---:|---:|
| `incumbent_v9` | `True` | 3 | 3 | 2 | 5 | 3 | 10 |
| `policy_only` | `False` | 0 | 126 | 2 | 5 | 3 | 10 |
| `q40` | `False` | 0 | 126 | 2 | 5 | 3 | 10 |
| `nr4` | `False` | 0 | 126 | 2 | 5 | 3 | 10 |
| `nr7` | `False` | 0 | 126 | 2 | 5 | 3 | 10 |

## Primary Base Summary (5-Slot LucidPro After-Tax Net Owner Payouts)

| Arm | Era | Block | Net/Yr | Net/Day | Delta vs Inc/Yr | Delta vs Inc/Day | p_adj vs Inc | Ruin | Worst 5% Outlay |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `policy_only` | era_2020_2023 | 21 | $7,786.31 | $30.90 | $+5,800.31 | $+23.02 | 0.043826 | 0.00% | $2,161.00 |
| `q40` | era_2020_2023 | 21 | $8,088.44 | $32.10 | $+6,102.43 | $+24.22 | 0.0394934 | 0.00% | $2,161.00 |
| `nr4` | era_2020_2023 | 21 | $7,502.94 | $29.77 | $+5,516.94 | $+21.89 | 0.043826 | 0.00% | $2,161.00 |
| `nr7` | era_2020_2023 | 21 | $7,661.89 | $30.40 | $+5,675.88 | $+22.52 | 0.043826 | 0.00% | $2,161.00 |
| `policy_only` | era_2020_2023 | 63 | $7,950.64 | $31.55 | $+5,891.85 | $+23.38 | 0.0373271 | 0.00% | $2,161.00 |
| `q40` | era_2020_2023 | 63 | $8,223.65 | $32.63 | $+6,164.86 | $+24.46 | 0.0321613 | 0.00% | $2,161.00 |
| `nr4` | era_2020_2023 | 63 | $7,693.65 | $30.53 | $+5,634.86 | $+22.36 | 0.0373271 | 0.00% | $2,161.00 |
| `nr7` | era_2020_2023 | 63 | $7,849.71 | $31.15 | $+5,790.92 | $+22.98 | 0.0373271 | 0.00% | $2,161.00 |
| `policy_only` | era_2024_2026 | 21 | $7,647.96 | $30.35 | $+5,665.10 | $+22.48 | 0.121313 | 0.00% | $2,161.00 |
| `q40` | era_2024_2026 | 21 | $6,028.62 | $23.92 | $+4,045.76 | $+16.05 | 0.134478 | 0.00% | $2,161.00 |
| `nr4` | era_2024_2026 | 21 | $6,375.53 | $25.30 | $+4,392.67 | $+17.43 | 0.133644 | 0.00% | $2,161.00 |
| `nr7` | era_2024_2026 | 21 | $6,630.97 | $26.31 | $+4,648.11 | $+18.44 | 0.133644 | 0.00% | $2,161.00 |
| `policy_only` | era_2024_2026 | 63 | $7,007.67 | $27.81 | $+5,073.30 | $+20.13 | 0.130478 | 0.00% | $2,161.00 |
| `q40` | era_2024_2026 | 63 | $4,600.16 | $18.25 | $+2,665.79 | $+10.58 | 0.173638 | 0.00% | $2,161.00 |
| `nr4` | era_2024_2026 | 63 | $5,218.53 | $20.71 | $+3,284.16 | $+13.03 | 0.168472 | 0.00% | $2,161.00 |
| `nr7` | era_2024_2026 | 63 | $5,476.82 | $21.73 | $+3,542.44 | $+14.06 | 0.163306 | 0.00% | $2,161.00 |

## Measured Archive Slippage Summary (`measured_1`, Jan–May 2026 pre-holdout archive; non-VORB generic sleeves use VBreak2 intraday proxy)

Diagnostic 1-micro archive slippage at `main_block` (VORB `6.85 / 0.57 / 0.00`, VBreak2 & generic proxy `1.71 / 2.73 / 0.22` entry/timed/stop ticks, `$1.00` RT fee; 5-month quote window, constant means, L1 depth extrapolation, does not establish live Gate D calibration).

| Arm | Era | Block | Net/Yr | Net/Day | Delta vs Inc/Yr | Delta vs Inc/Day | p_adj vs Inc | Ruin | Worst 5% Outlay |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `policy_only` | era_2020_2023 | 21 | $5,200.44 | $20.64 | $+4,095.05 | $+16.25 | 0.0963173 | 0.00% | $2,161.00 |
| `q40` | era_2020_2023 | 21 | $5,367.49 | $21.30 | $+4,262.10 | $+16.91 | 0.0963173 | 0.00% | $2,161.00 |
| `nr4` | era_2020_2023 | 21 | $4,842.93 | $19.22 | $+3,737.55 | $+14.83 | 0.0963173 | 0.00% | $2,161.00 |
| `nr7` | era_2020_2023 | 21 | $5,084.42 | $20.18 | $+3,979.04 | $+15.79 | 0.0963173 | 0.00% | $2,161.00 |
| `policy_only` | era_2024_2026 | 21 | $5,362.86 | $21.28 | $+3,936.69 | $+15.62 | 0.184803 | 0.00% | $2,161.00 |
| `q40` | era_2024_2026 | 21 | $3,814.25 | $15.14 | $+2,388.07 | $+9.48 | 0.205966 | 0.00% | $2,161.00 |
| `nr4` | era_2024_2026 | 21 | $4,098.59 | $16.26 | $+2,672.42 | $+10.60 | 0.205966 | 0.00% | $2,161.00 |
| `nr7` | era_2024_2026 | 21 | $4,320.71 | $17.15 | $+2,894.54 | $+11.49 | 0.205966 | 0.00% | $2,161.00 |

Ledger head (`n_trials=113235`): `99d1da3f644af16e52aae0106f03b45d62e950ae9e5288157a0856dabf03b8a4`
