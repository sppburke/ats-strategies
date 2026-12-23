# Phase-1 LucidPro $50K Study Report: p1s0004-slot08-balanced_open_vwap_overshoot_fade_v1

- **Lead arm:** `z200_er10` -> **`KEEP`**
- **Mode:** `composite` | **Study counter:** `s=4` (`alpha_s=0.005`, `B=1000`)
- **Provenance:** `cbede9e94c80cbfc70c0c3dacb690e514b9f51b0` | **Dataset:** `unadj_dev minus 2 incomplete sessions < 2026-08-01T00:00:00Z + nt_backadj minus 12 incomplete sessions < 2026-08-01T00:00:00Z`
- **Live calibration (`execution_physics.v1`):** `UNCALIBRATED` (0 verified distinct v48 fills)

## Decisions

- `z200_er16`: **KEEP** ([vs_inc] era_2020_2023: P(ruin) rises; [vs_inc] era_2020_2023: worst-5% outlay rises; [vs_inc] era_2020_2023: fails the all_in_3.30 stress; [vs_inc] era_2020_2023: fails the track2_2tick stress; [vs_inc] era_2020_2023: fails the track2_4tick stress; [vs_inc] era_2020_2023: fails the list_223 stress; [vs_zero] era_2020_2023 L=21: gain is below delta_min or not significant; [vs_zero] era_2020_2023 L=63: gain is below delta_min or not significant; [vs_zero] era_2024_2026 L=21: gain is below delta_min or not significant; [vs_zero] era_2024_2026 L=63: gain is below delta_min or not significant; [vs_zero] adjacent grid check fails)
- `z200_er10`: **KEEP** ([vs_inc] era_2020_2023: P(ruin) rises; [vs_inc] era_2020_2023: worst-5% outlay rises; [vs_zero] era_2020_2023 L=21: gain is below delta_min or not significant; [vs_zero] era_2020_2023 L=63: gain is below delta_min or not significant; [vs_zero] era_2024_2026 L=21: gain is below delta_min or not significant; [vs_zero] era_2024_2026 L=63: gain is below delta_min or not significant; [vs_zero] adjacent grid check fails)
- `z250_er16`: **KEEP** ([vs_inc] era_2020_2023 L=21: 90% CI ends below delta_min; [vs_inc] era_2020_2023 L=63: 90% CI ends below delta_min; [vs_inc] era_2020_2023: worst-5% outlay rises; [vs_inc] era_2020_2023: fails the half_edge stress; [vs_inc] era_2020_2023: fails the all_in_3.30 stress; [vs_inc] era_2020_2023: fails the track2_2tick stress; [vs_inc] era_2020_2023: fails the track2_4tick stress; [vs_inc] era_2020_2023: fails the list_223 stress; [vs_inc] era_2024_2026: worst-5% outlay rises; [vs_inc] era_2024_2026: fails the half_edge stress; [vs_inc] era_2024_2026: fails the all_in_3.30 stress; [vs_inc] era_2024_2026: fails the track2_2tick stress; [vs_inc] era_2024_2026: fails the track2_4tick stress; [vs_inc] era_2024_2026: fails the list_223 stress; [vs_zero] era_2020_2023: fails the half_edge stress; [vs_zero] era_2020_2023: fails the track2_4tick stress; [vs_zero] era_2024_2026: fails the half_edge stress)
- `z250_er10`: **KEEP** ([vs_inc] era_2020_2023 L=21: 90% CI ends below delta_min; [vs_inc] era_2020_2023 L=63: 90% CI ends below delta_min; [vs_inc] era_2020_2023: worst-5% outlay rises; [vs_inc] era_2020_2023: fails the half_edge stress; [vs_inc] era_2020_2023: fails the all_in_3.30 stress; [vs_inc] era_2020_2023: fails the track2_2tick stress; [vs_inc] era_2020_2023: fails the track2_4tick stress; [vs_inc] era_2020_2023: fails the list_223 stress; [vs_inc] era_2024_2026: worst-5% outlay rises; [vs_inc] era_2024_2026: fails the half_edge stress; [vs_inc] era_2024_2026: fails the all_in_3.30 stress; [vs_inc] era_2024_2026: fails the track2_2tick stress; [vs_inc] era_2024_2026: fails the track2_4tick stress; [vs_inc] era_2024_2026: fails the list_223 stress; [vs_zero] era_2020_2023: fails the half_edge stress; [vs_zero] era_2020_2023: fails the track2_4tick stress; [vs_zero] era_2024_2026: fails the half_edge stress)

## Primary Base Summary (5-Slot LucidPro After-Tax Net Owner Payouts)

| Arm | Era | Block | Net/Yr | Net/Day | Delta vs Inc/Yr | Delta vs Inc/Day | p_adj vs Inc | Ruin | Worst 5% Outlay |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `z200_er16` | era_2020_2023 | 21 | $1,799.36 | $7.14 | $-97.05 | $-0.39 | 0.771229 | 0.03% | $1,924.61 |
| `z200_er10` | era_2020_2023 | 21 | $2,014.59 | $7.99 | $+118.18 | $+0.47 | 0.76024 | 0.03% | $1,892.90 |
| `z250_er16` | era_2020_2023 | 21 | $1,367.91 | $5.43 | $-528.50 | $-2.10 | 0.788212 | 0.00% | $1,847.92 |
| `z250_er10` | era_2020_2023 | 21 | $1,444.64 | $5.73 | $-451.77 | $-1.79 | 0.788212 | 0.00% | $1,853.18 |
| `z200_er16` | era_2020_2023 | 63 | $1,829.89 | $7.26 | $-311.42 | $-1.24 | 0.82018 | 0.00% | $1,824.67 |
| `z200_er10` | era_2020_2023 | 63 | $2,162.42 | $8.58 | $+21.12 | $+0.08 | 0.79021 | 0.00% | $1,854.62 |
| `z250_er16` | era_2020_2023 | 63 | $1,325.58 | $5.26 | $-815.72 | $-3.24 | 0.82018 | 0.00% | $1,975.16 |
| `z250_er10` | era_2020_2023 | 63 | $1,595.52 | $6.33 | $-545.79 | $-2.17 | 0.82018 | 0.00% | $1,803.32 |
| `z200_er16` | era_2024_2026 | 21 | $2,797.61 | $11.10 | $+747.06 | $+2.96 | 0.588412 | 0.00% | $1,677.41 |
| `z200_er10` | era_2024_2026 | 21 | $2,496.65 | $9.91 | $+446.11 | $+1.77 | 0.622378 | 0.00% | $1,691.55 |
| `z250_er16` | era_2024_2026 | 21 | $1,985.42 | $7.88 | $-65.13 | $-0.26 | 0.681319 | 0.00% | $1,911.67 |
| `z250_er10` | era_2024_2026 | 21 | $1,702.16 | $6.75 | $-348.39 | $-1.38 | 0.681319 | 0.00% | $1,849.84 |
| `z200_er16` | era_2024_2026 | 63 | $2,607.66 | $10.35 | $+659.20 | $+2.62 | 0.594406 | 0.00% | $1,623.68 |
| `z200_er10` | era_2024_2026 | 63 | $2,463.44 | $9.78 | $+514.97 | $+2.04 | 0.594406 | 0.00% | $1,566.67 |
| `z250_er16` | era_2024_2026 | 63 | $2,095.94 | $8.32 | $+147.47 | $+0.59 | 0.631369 | 0.00% | $1,509.44 |
| `z250_er10` | era_2024_2026 | 63 | $1,642.23 | $6.52 | $-306.23 | $-1.22 | 0.642358 | 0.00% | $1,539.18 |

Ledger head (`n_trials=113235`): `79d3297f34ab2c04506323e0269e2f6f9d8ff28923d31bcf86659bbafffdc3e2`
