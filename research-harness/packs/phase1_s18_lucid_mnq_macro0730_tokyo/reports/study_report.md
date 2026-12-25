# Phase-1 LucidPro $50K Study Report: phase1_s18_lucid_mnq_macro0730_tokyo-s18

- **Lead arm:** `macro` -> **`INSUFFICIENT_EVIDENCE`**
- **Mode:** `composite` | **Eval mode:** `incumbent_v48` | **Study counter:** `s=18` (`alpha_s=0.000292398`, `B=6000`, `horizon=252`, `stride=21`, `outlay_budget=$2,500.00`)
- **Provenance:** `ab064d34af4b386c8d424543fc1bd13e85631a13` | **Dataset:** `unadj_dev < 2026-08-01T00:00:00Z + nt_backadj < 2026-08-01T00:00:00Z`
- **Live calibration (`execution_physics.v1`):** `UNCALIBRATED` (0 verified distinct v48+ fills; slots[VBreak2=0(insuff), VORB=0(insuff)] sizes[1-5=0(insuff), 20-40=0(insuff), 6-19=0(insuff)])

## Decisions

- `policy_only`: **INSUFFICIENT_EVIDENCE** ([vs_inc] era_2024_2026 L=21: gain is below delta_min or not significant; [vs_inc] era_2024_2026 L=63: gain is below delta_min or not significant; [vs_zero] era_2024_2026 L=21: gain is below delta_min or not significant; [vs_zero] era_2024_2026 L=63: gain is below delta_min or not significant; era_2020_2023 L=21: p_adj_vs_inc=0.0691551 > alpha_s=0.000292398; era_2020_2023 L=21: p_adj_vs_zero=0.0638227 > alpha_s=0.000292398; era_2020_2023 L=63: p_adj_vs_inc=0.0614898 > alpha_s=0.000292398; era_2020_2023 L=63: p_adj_vs_zero=0.0556574 > alpha_s=0.000292398; era_2024_2026 L=21: p_adj_vs_inc=0.163306 > alpha_s=0.000292398; era_2024_2026 L=21: p_adj_vs_zero=0.135144 > alpha_s=0.000292398; era_2024_2026 L=63: p_adj_vs_inc=0.164473 > alpha_s=0.000292398; era_2024_2026 L=63: p_adj_vs_zero=0.128312 > alpha_s=0.000292398)
- `tokyo`: **KEEP** ([vs_inc] era_2020_2023: fails the half_edge stress; [vs_inc] era_2020_2023: fails the all_in_3.30 stress; [vs_inc] era_2020_2023: fails the track2_2tick stress; [vs_inc] era_2020_2023: fails the track2_4tick stress; [vs_inc] era_2024_2026: fails the track2_4tick stress; [vs_zero] era_2020_2023: fails the half_edge stress; [vs_zero] era_2020_2023: fails the all_in_3.30 stress; [vs_zero] era_2020_2023: fails the track2_4tick stress; [vs_zero] era_2024_2026: fails the track2_4tick stress)
- `macro`: **INSUFFICIENT_EVIDENCE** ([vs_inc] era_2024_2026 L=21: gain is below delta_min or not significant; [vs_inc] era_2024_2026 L=63: gain is below delta_min or not significant; [vs_zero] era_2024_2026 L=21: gain is below delta_min or not significant; era_2020_2023 L=21: p_adj_vs_inc=0.064156 > alpha_s=0.000292398; era_2020_2023 L=21: p_adj_vs_zero=0.0554908 > alpha_s=0.000292398; era_2020_2023 L=63: p_adj_vs_inc=0.0449925 > alpha_s=0.000292398; era_2020_2023 L=63: p_adj_vs_zero=0.0408265 > alpha_s=0.000292398; era_2024_2026 L=21: p_adj_vs_inc=0.138644 > alpha_s=0.000292398; era_2024_2026 L=21: p_adj_vs_zero=0.109148 > alpha_s=0.000292398; era_2024_2026 L=63: p_adj_vs_inc=0.122646 > alpha_s=0.000292398; era_2024_2026 L=63: p_adj_vs_zero=0.095984 > alpha_s=0.000292398)
- `combo`: **KEEP** ([vs_inc] era_2020_2023: fails the half_edge stress; [vs_inc] era_2020_2023: fails the all_in_3.30 stress; [vs_inc] era_2020_2023: fails the track2_2tick stress; [vs_inc] era_2020_2023: fails the track2_4tick stress; [vs_inc] era_2024_2026: fails the track2_4tick stress; [vs_zero] era_2020_2023: fails the half_edge stress; [vs_zero] era_2020_2023: fails the all_in_3.30 stress; [vs_zero] era_2020_2023: fails the track2_4tick stress)

## Effective Funded Policies

| Arm | Reserves (P1..P5) | Min Request | P1 Day Cap | Repeat Day Cap | Risk1 | Risk2 |
|---|---|---:|---:|---:|---:|---:|
| `incumbent_v9` | `[2000.0, 2000.0, 2000.0, 2000.0, 2000.0]` | $500.00 | $300.00 | $300.00 | 0.075 | 0.1 |
| `policy_only` | `[2000.0, 2000.0, 2000.0, 2000.0, 0.0]` | $2,000.00 | $1,500.00 | $950.00 | 0.075 | 0.125 |
| `tokyo` | `[2000.0, 2000.0, 2000.0, 2000.0, 0.0]` | $2,000.00 | $1,500.00 | $950.00 | 0.075 | 0.125 |
| `macro` | `[2000.0, 2000.0, 2000.0, 2000.0, 0.0]` | $2,000.00 | $1,500.00 | $950.00 | 0.075 | 0.125 |
| `combo` | `[2000.0, 2000.0, 2000.0, 2000.0, 0.0]` | $2,000.00 | $1,500.00 | $950.00 | 0.075 | 0.125 |

## Effective Fleet Coordination

| Arm | Canary Gate | Stagger | Rebuy Cooldown | Freeze Fails | Freeze Sessions | Stop Fails | Sync Law3 Pause |
|---|---|---:|---:|---:|---:|---:|---:|
| `incumbent_v9` | `True` | 3 | 3 | 2 | 5 | 3 | 10 |
| `policy_only` | `False` | 0 | 126 | 2 | 5 | 3 | 10 |
| `tokyo` | `False` | 0 | 126 | 2 | 5 | 3 | 10 |
| `macro` | `False` | 0 | 126 | 2 | 5 | 3 | 10 |
| `combo` | `False` | 0 | 126 | 2 | 5 | 3 | 10 |

## Primary Base Summary (5-Slot LucidPro After-Tax Net Owner Payouts)

| Arm | Era | Block | Net/Yr | Net/Day | Delta vs Inc/Yr | Delta vs Inc/Day | p_adj vs Inc | Ruin | Worst 5% Outlay |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `policy_only` | era_2020_2023 | 21 | $7,786.31 | $30.90 | $+5,800.31 | $+23.02 | 0.0691551 | 0.00% | $2,161.00 |
| `tokyo` | era_2020_2023 | 21 | $3,527.47 | $14.00 | $+1,541.46 | $+6.12 | 0.261623 | 0.00% | $2,161.00 |
| `macro` | era_2020_2023 | 21 | $8,422.81 | $33.42 | $+6,436.81 | $+25.54 | 0.064156 | 0.00% | $2,161.00 |
| `combo` | era_2020_2023 | 21 | $4,231.40 | $16.79 | $+2,245.40 | $+8.91 | 0.243959 | 0.00% | $2,161.00 |
| `policy_only` | era_2020_2023 | 63 | $7,950.64 | $31.55 | $+5,891.85 | $+23.38 | 0.0614898 | 0.00% | $2,161.00 |
| `tokyo` | era_2020_2023 | 63 | $3,886.88 | $15.42 | $+1,828.09 | $+7.25 | 0.251291 | 0.00% | $2,161.00 |
| `macro` | era_2020_2023 | 63 | $8,815.91 | $34.98 | $+6,757.12 | $+26.81 | 0.0449925 | 0.00% | $2,161.00 |
| `combo` | era_2020_2023 | 63 | $4,527.14 | $17.96 | $+2,468.35 | $+9.80 | 0.232961 | 0.00% | $2,161.00 |
| `policy_only` | era_2024_2026 | 21 | $7,647.96 | $30.35 | $+5,665.10 | $+22.48 | 0.163306 | 0.00% | $2,161.00 |
| `tokyo` | era_2024_2026 | 21 | $5,234.98 | $20.77 | $+3,252.12 | $+12.91 | 0.192301 | 0.00% | $2,161.00 |
| `macro` | era_2024_2026 | 21 | $8,490.04 | $33.69 | $+6,507.17 | $+25.82 | 0.138644 | 0.00% | $2,161.00 |
| `combo` | era_2024_2026 | 21 | $6,140.48 | $24.37 | $+4,157.61 | $+16.50 | 0.192301 | 0.00% | $2,161.00 |
| `policy_only` | era_2024_2026 | 63 | $7,007.67 | $27.81 | $+5,073.30 | $+20.13 | 0.164473 | 0.00% | $2,161.00 |
| `tokyo` | era_2024_2026 | 63 | $3,937.00 | $15.62 | $+2,002.63 | $+7.95 | 0.250792 | 0.00% | $2,161.00 |
| `macro` | era_2024_2026 | 63 | $8,444.65 | $33.51 | $+6,510.28 | $+25.83 | 0.122646 | 0.00% | $2,161.00 |
| `combo` | era_2024_2026 | 63 | $5,898.18 | $23.41 | $+3,963.81 | $+15.73 | 0.207299 | 0.00% | $2,161.00 |

## Measured Archive Slippage Summary (`measured_1`, Jan–May 2026 pre-holdout archive; non-VORB generic sleeves use VBreak2 intraday proxy)

Diagnostic 1-micro archive slippage at `main_block` (VORB `6.85 / 0.57 / 0.00`, VBreak2 & generic proxy `1.71 / 2.73 / 0.22` entry/timed/stop ticks, `$1.00` RT fee; 5-month quote window, constant means, L1 depth extrapolation, does not establish live Gate D calibration).

| Arm | Era | Block | Net/Yr | Net/Day | Delta vs Inc/Yr | Delta vs Inc/Day | p_adj vs Inc | Ruin | Worst 5% Outlay |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `policy_only` | era_2020_2023 | 21 | $5,200.44 | $20.64 | $+4,095.05 | $+16.25 | 0.153308 | 0.00% | $2,161.00 |
| `tokyo` | era_2020_2023 | 21 | $1,101.54 | $4.37 | $-3.85 | $-0.02 | 0.454758 | 0.00% | $2,161.00 |
| `macro` | era_2020_2023 | 21 | $5,637.70 | $22.37 | $+4,532.32 | $+17.99 | 0.153308 | 0.00% | $2,161.00 |
| `combo` | era_2020_2023 | 21 | $1,347.57 | $5.35 | $+242.18 | $+0.96 | 0.454758 | 0.00% | $2,161.00 |
| `policy_only` | era_2024_2026 | 21 | $5,362.86 | $21.28 | $+3,936.69 | $+15.62 | 0.249792 | 0.00% | $2,161.00 |
| `tokyo` | era_2024_2026 | 21 | $2,450.37 | $9.72 | $+1,024.20 | $+4.06 | 0.346109 | 0.00% | $2,161.00 |
| `macro` | era_2024_2026 | 21 | $5,968.62 | $23.69 | $+4,542.45 | $+18.03 | 0.243459 | 0.00% | $2,161.00 |
| `combo` | era_2024_2026 | 21 | $3,015.68 | $11.97 | $+1,589.51 | $+6.31 | 0.346109 | 0.00% | $2,161.00 |

Ledger head (`n_trials=113235`): `e4541e57282f1319b7ae7359ff8d83f078ba1484aa38e9da19c9da7fe04b77bf`
