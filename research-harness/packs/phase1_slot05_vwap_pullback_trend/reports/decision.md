# Phase-1 LucidPro $50K Study Report: phase1_slot05_vwap_pullback_trend-s5

- **Lead arm:** `tz200_pz100` -> **`KEEP`**
- **Mode:** `composite` | **Study counter:** `s=5` (`alpha_s=0.00333333`, `B=1000`)
- **Provenance:** `65bdb6c1991f0bed7fbe3d1b4d7f48bd505487e9` | **Dataset:** `unadj_dev < 2026-08-01T00:00:00Z + nt_backadj minus 2019-06-13 < 2026-08-01T00:00:00Z`
- **Live calibration (`execution_physics.v1`):** `UNCALIBRATED` (0 verified distinct v48 fills)

## Decisions

- `tz150_pz050`: **KEEP** ([vs_inc] era_2024_2026 L=63: 90% CI ends below delta_min; [vs_inc] era_2020_2023: worst-5% outlay rises; [vs_inc] era_2024_2026: fails the half_edge stress; [vs_inc] era_2024_2026: fails the all_in_3.30 stress; [vs_inc] era_2024_2026: fails the track2_2tick stress; [vs_inc] era_2024_2026: fails the track2_4tick stress; [vs_inc] era_2024_2026: fails the list_223 stress; [vs_zero] era_2024_2026: fails the half_edge stress)
- `tz150_pz100`: **KEEP** ([vs_inc] era_2020_2023: worst-5% outlay rises; [vs_inc] era_2020_2023: fails the half_edge stress; [vs_inc] era_2024_2026: worst-5% outlay rises; [vs_inc] era_2024_2026: fails the half_edge stress; [vs_inc] era_2024_2026: fails the all_in_3.30 stress; [vs_inc] era_2024_2026: fails the track2_2tick stress; [vs_inc] era_2024_2026: fails the track2_4tick stress; [vs_inc] era_2024_2026: fails the list_223 stress; [vs_zero] era_2024_2026: fails the half_edge stress)
- `tz200_pz050`: **KEEP** ([vs_inc] era_2020_2023: worst-5% outlay rises; [vs_inc] era_2020_2023: fails the half_edge stress; [vs_inc] era_2024_2026: P(ruin) rises; [vs_inc] era_2024_2026: worst-5% outlay rises; [vs_inc] era_2024_2026: fails the half_edge stress; [vs_inc] era_2024_2026: fails the all_in_3.30 stress; [vs_inc] era_2024_2026: fails the track2_2tick stress; [vs_inc] era_2024_2026: fails the track2_4tick stress; [vs_inc] era_2024_2026: fails the list_223 stress; [vs_zero] era_2024_2026: fails the half_edge stress)
- `tz200_pz100`: **KEEP** ([vs_inc] era_2020_2023: worst-5% outlay rises; [vs_inc] era_2020_2023: fails the half_edge stress; [vs_inc] era_2020_2023: fails the track2_2tick stress; [vs_zero] era_2020_2023 L=21: gain is below delta_min or not significant; [vs_zero] era_2020_2023 L=63: gain is below delta_min or not significant; [vs_zero] era_2024_2026 L=21: gain is below delta_min or not significant; [vs_zero] era_2024_2026 L=63: gain is below delta_min or not significant; [vs_zero] adjacent grid check fails)

## Primary Base Summary (5-Slot LucidPro After-Tax Net Owner Payouts)

| Arm | Era | Block | Net/Yr | Net/Day | Delta vs Inc/Yr | Delta vs Inc/Day | p_adj vs Inc | Ruin | Worst 5% Outlay |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `tz150_pz050` | era_2020_2023 | 21 | $2,235.67 | $8.87 | $+339.26 | $+1.35 | 0.648352 | 0.00% | $1,811.80 |
| `tz150_pz100` | era_2020_2023 | 21 | $2,153.61 | $8.55 | $+257.20 | $+1.02 | 0.648352 | 0.00% | $1,832.73 |
| `tz200_pz050` | era_2020_2023 | 21 | $2,008.24 | $7.97 | $+111.83 | $+0.44 | 0.648352 | 0.00% | $1,771.22 |
| `tz200_pz100` | era_2020_2023 | 21 | $1,982.07 | $7.87 | $+85.66 | $+0.34 | 0.648352 | 0.00% | $1,807.18 |
| `tz150_pz050` | era_2020_2023 | 63 | $2,403.49 | $9.54 | $+262.18 | $+1.04 | 0.686314 | 0.00% | $1,726.48 |
| `tz150_pz100` | era_2020_2023 | 63 | $2,253.90 | $8.94 | $+112.60 | $+0.45 | 0.71029 | 0.00% | $1,798.91 |
| `tz200_pz050` | era_2020_2023 | 63 | $2,108.96 | $8.37 | $-32.35 | $-0.13 | 0.71029 | 0.00% | $1,723.33 |
| `tz200_pz100` | era_2020_2023 | 63 | $2,019.02 | $8.01 | $-122.29 | $-0.49 | 0.71029 | 0.00% | $1,874.45 |
| `tz150_pz050` | era_2024_2026 | 21 | $1,451.85 | $5.76 | $-598.69 | $-2.38 | 0.739261 | 0.00% | $1,784.03 |
| `tz150_pz100` | era_2024_2026 | 21 | $2,054.39 | $8.15 | $+3.85 | $+0.02 | 0.739261 | 0.00% | $1,825.51 |
| `tz200_pz050` | era_2024_2026 | 21 | $1,887.10 | $7.49 | $-163.45 | $-0.65 | 0.739261 | 0.03% | $1,867.00 |
| `tz200_pz100` | era_2024_2026 | 21 | $2,248.66 | $8.92 | $+198.11 | $+0.79 | 0.727273 | 0.00% | $1,731.47 |
| `tz150_pz050` | era_2024_2026 | 63 | $1,118.63 | $4.44 | $-829.84 | $-3.29 | 0.76024 | 0.00% | $1,671.73 |
| `tz150_pz100` | era_2024_2026 | 63 | $1,789.24 | $7.10 | $-159.22 | $-0.63 | 0.76024 | 0.00% | $2,028.60 |
| `tz200_pz050` | era_2024_2026 | 63 | $1,535.07 | $6.09 | $-413.40 | $-1.64 | 0.76024 | 0.00% | $1,567.65 |
| `tz200_pz100` | era_2024_2026 | 63 | $2,172.97 | $8.62 | $+224.50 | $+0.89 | 0.74026 | 0.00% | $1,728.74 |

Ledger head (`n_trials=113235`): `4ad4b4225c51cd12ea4a7528deaa60ba2deddb14692dbfe8aa7e1569df8c3b0b`
