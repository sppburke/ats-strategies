# Phase-1 LucidPro $50K Study Report: phase1_s14_lucid_mnq_clv_drift

- **Lead arm:** `policy_only` -> **`INSUFFICIENT_EVIDENCE`**
- **Mode:** `composite` | **Eval mode:** `same` | **Study counter:** `s=14` (`alpha_s=0.00047619`, `B=6000`, `horizon=252`, `stride=21`, `outlay_budget=$2,500.00`)
- **Provenance:** `f844e15fec79b48cad84e21c58e95fb09f4097d0` | **Dataset:** `unadj_dev < 2026-08-01T00:00:00Z + nt_backadj < 2026-08-01T00:00:00Z`
- **Live calibration (`execution_physics.v1`):** `UNCALIBRATED` (0 verified distinct v48+ fills; slots[VBreak2=0(insuff), VORB=0(insuff)] sizes[1-5=0(insuff), 20-40=0(insuff), 6-19=0(insuff)])

## Decisions

- `clv_08`: **INSUFFICIENT_EVIDENCE** ([vs_inc] era_2020_2023 L=21: gain is below delta_min or not significant; [vs_inc] era_2020_2023 L=63: gain is below delta_min or not significant; [vs_inc] era_2024_2026 L=21: gain is below delta_min or not significant; [vs_inc] era_2024_2026 L=63: gain is below delta_min or not significant; [vs_zero] era_2020_2023 L=21: gain is below delta_min or not significant; [vs_zero] era_2020_2023 L=63: gain is below delta_min or not significant; [vs_zero] era_2024_2026 L=21: gain is below delta_min or not significant; [vs_zero] era_2024_2026 L=63: gain is below delta_min or not significant; era_2020_2023 L=21: p_adj_vs_inc=0.111481 > alpha_s=0.00047619; era_2020_2023 L=21: p_adj_vs_zero=0.0784869 > alpha_s=0.00047619; era_2020_2023 L=63: p_adj_vs_inc=0.117314 > alpha_s=0.00047619; era_2020_2023 L=63: p_adj_vs_zero=0.0794868 > alpha_s=0.00047619; era_2024_2026 L=21: p_adj_vs_inc=0.155141 > alpha_s=0.00047619; era_2024_2026 L=21: p_adj_vs_zero=0.118814 > alpha_s=0.00047619; era_2024_2026 L=63: p_adj_vs_inc=0.176304 > alpha_s=0.00047619; era_2024_2026 L=63: p_adj_vs_zero=0.123146 > alpha_s=0.00047619)
- `clv_16`: **INSUFFICIENT_EVIDENCE** ([vs_inc] era_2020_2023 L=21: gain is below delta_min or not significant; [vs_inc] era_2020_2023 L=63: gain is below delta_min or not significant; [vs_inc] era_2024_2026 L=21: gain is below delta_min or not significant; [vs_inc] era_2024_2026 L=63: gain is below delta_min or not significant; [vs_zero] era_2024_2026 L=21: gain is below delta_min or not significant; [vs_zero] era_2024_2026 L=63: gain is below delta_min or not significant; era_2020_2023 L=21: p_adj_vs_inc=0.0886519 > alpha_s=0.00047619; era_2020_2023 L=21: p_adj_vs_zero=0.0683219 > alpha_s=0.00047619; era_2020_2023 L=63: p_adj_vs_inc=0.0911515 > alpha_s=0.00047619; era_2020_2023 L=63: p_adj_vs_zero=0.067822 > alpha_s=0.00047619; era_2024_2026 L=21: p_adj_vs_inc=0.126812 > alpha_s=0.00047619; era_2024_2026 L=21: p_adj_vs_zero=0.103316 > alpha_s=0.00047619; era_2024_2026 L=63: p_adj_vs_inc=0.137144 > alpha_s=0.00047619; era_2024_2026 L=63: p_adj_vs_zero=0.110315 > alpha_s=0.00047619)
- `policy_only`: **INSUFFICIENT_EVIDENCE** ([vs_inc] era_2024_2026 L=21: gain is below delta_min or not significant; [vs_inc] era_2024_2026 L=63: gain is below delta_min or not significant; [vs_zero] era_2024_2026 L=21: gain is below delta_min or not significant; [vs_zero] era_2024_2026 L=63: gain is below delta_min or not significant; era_2020_2023 L=21: p_adj_vs_inc=0.053991 > alpha_s=0.00047619; era_2020_2023 L=21: p_adj_vs_zero=0.0473254 > alpha_s=0.00047619; era_2020_2023 L=63: p_adj_vs_inc=0.0518247 > alpha_s=0.00047619; era_2020_2023 L=63: p_adj_vs_zero=0.0423263 > alpha_s=0.00047619; era_2024_2026 L=21: p_adj_vs_inc=0.126812 > alpha_s=0.00047619; era_2024_2026 L=21: p_adj_vs_zero=0.103316 > alpha_s=0.00047619; era_2024_2026 L=63: p_adj_vs_inc=0.137144 > alpha_s=0.00047619; era_2024_2026 L=63: p_adj_vs_zero=0.110315 > alpha_s=0.00047619)

## Effective Funded Policies

| Arm | Reserves (P1..P5) | Min Request | P1 Day Cap | Repeat Day Cap | Risk1 | Risk2 |
|---|---|---:|---:|---:|---:|---:|
| `incumbent_v9` | `[2000.0, 2000.0, 2000.0, 2000.0, 2000.0]` | $500.00 | $300.00 | $300.00 | 0.075 | 0.1 |
| `clv_08` | `[2000.0, 2000.0, 2000.0, 2000.0, 0.0]` | $2,000.00 | $1,500.00 | $950.00 | 0.075 | 0.125 |
| `clv_16` | `[2000.0, 2000.0, 2000.0, 2000.0, 0.0]` | $2,000.00 | $1,500.00 | $950.00 | 0.075 | 0.125 |
| `policy_only` | `[2000.0, 2000.0, 2000.0, 2000.0, 0.0]` | $2,000.00 | $1,500.00 | $950.00 | 0.075 | 0.125 |

## Effective Fleet Coordination

| Arm | Canary Gate | Stagger | Rebuy Cooldown | Freeze Fails | Freeze Sessions | Stop Fails | Sync Law3 Pause |
|---|---|---:|---:|---:|---:|---:|---:|
| `incumbent_v9` | `True` | 3 | 3 | 2 | 5 | 3 | 10 |
| `clv_08` | `False` | 0 | 126 | 2 | 5 | 3 | 10 |
| `clv_16` | `False` | 0 | 126 | 2 | 5 | 3 | 10 |
| `policy_only` | `False` | 0 | 126 | 2 | 5 | 3 | 10 |

## Primary Base Summary (5-Slot LucidPro After-Tax Net Owner Payouts)

| Arm | Era | Block | Net/Yr | Net/Day | Delta vs Inc/Yr | Delta vs Inc/Day | p_adj vs Inc | Ruin | Worst 5% Outlay |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `clv_08` | era_2020_2023 | 21 | $5,440.29 | $21.59 | $+3,454.28 | $+13.71 | 0.111481 | 0.00% | $2,161.00 |
| `clv_16` | era_2020_2023 | 21 | $6,552.63 | $26.00 | $+4,566.62 | $+18.12 | 0.0886519 | 0.00% | $2,161.00 |
| `policy_only` | era_2020_2023 | 21 | $7,786.31 | $30.90 | $+5,800.31 | $+23.02 | 0.053991 | 0.00% | $2,161.00 |
| `clv_08` | era_2020_2023 | 63 | $5,470.13 | $21.71 | $+3,411.33 | $+13.54 | 0.117314 | 0.00% | $2,161.00 |
| `clv_16` | era_2020_2023 | 63 | $6,514.66 | $25.85 | $+4,455.87 | $+17.68 | 0.0911515 | 0.00% | $2,161.00 |
| `policy_only` | era_2020_2023 | 63 | $7,950.64 | $31.55 | $+5,891.85 | $+23.38 | 0.0518247 | 0.00% | $2,161.00 |
| `clv_08` | era_2024_2026 | 21 | $5,742.80 | $22.79 | $+3,759.93 | $+14.92 | 0.155141 | 0.00% | $2,161.00 |
| `clv_16` | era_2024_2026 | 21 | $7,695.39 | $30.54 | $+5,712.52 | $+22.67 | 0.126812 | 0.00% | $2,161.00 |
| `policy_only` | era_2024_2026 | 21 | $7,647.96 | $30.35 | $+5,665.10 | $+22.48 | 0.126812 | 0.00% | $2,161.00 |
| `clv_08` | era_2024_2026 | 63 | $4,634.58 | $18.39 | $+2,700.21 | $+10.72 | 0.176304 | 0.00% | $2,161.00 |
| `clv_16` | era_2024_2026 | 63 | $6,651.81 | $26.40 | $+4,717.44 | $+18.72 | 0.137144 | 0.00% | $2,161.00 |
| `policy_only` | era_2024_2026 | 63 | $7,007.67 | $27.81 | $+5,073.30 | $+20.13 | 0.137144 | 0.00% | $2,161.00 |

## Measured Archive Slippage Summary (`measured_1`, Jan–May 2026 pre-holdout archive; non-VORB generic sleeves use VBreak2 intraday proxy)

Diagnostic 1-micro archive slippage at `main_block` (VORB `6.85 / 0.57 / 0.00`, VBreak2 & generic proxy `1.71 / 2.73 / 0.22` entry/timed/stop ticks, `$1.00` RT fee; 5-month quote window, constant means, L1 depth extrapolation, does not establish live Gate D calibration).

| Arm | Era | Block | Net/Yr | Net/Day | Delta vs Inc/Yr | Delta vs Inc/Day | p_adj vs Inc | Ruin | Worst 5% Outlay |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `clv_08` | era_2020_2023 | 21 | $2,935.73 | $11.65 | $+1,830.34 | $+7.26 | 0.197467 | 0.00% | $2,161.00 |
| `clv_16` | era_2020_2023 | 21 | $4,019.54 | $15.95 | $+2,914.15 | $+11.56 | 0.158474 | 0.00% | $2,161.00 |
| `policy_only` | era_2020_2023 | 21 | $5,200.44 | $20.64 | $+4,095.05 | $+16.25 | 0.116147 | 0.00% | $2,161.00 |
| `clv_08` | era_2024_2026 | 21 | $3,622.51 | $14.38 | $+2,196.34 | $+8.72 | 0.224629 | 0.00% | $2,161.00 |
| `clv_16` | era_2024_2026 | 21 | $5,400.66 | $21.43 | $+3,974.49 | $+15.77 | 0.196801 | 0.00% | $2,161.00 |
| `policy_only` | era_2024_2026 | 21 | $5,362.86 | $21.28 | $+3,936.69 | $+15.62 | 0.196801 | 0.00% | $2,161.00 |

Ledger head (`n_trials=113234`): `6eea7675e0abdddac9e22d6a7243f9c2ebe3b5af2a2f5e82ef84511833d5fb2d`
