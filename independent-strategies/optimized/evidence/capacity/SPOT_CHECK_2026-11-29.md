# Before and after the repair of the cost library: ten runs

Each run was evaluated twice on 2026-11-29, once with the library as it was before the review (`opt/lib_before_fix2`) and once with the
repaired library that was installed at 01:07 CT (`opt/lib`). One contract, main cost scenario (`sel`). The script is `opt/fix3check/spot.py`
in the working copy; its two outputs are `orig.json` and `fixed.json` there.

| Run | Trades before / after | Net $/day before | after | Sharpe before | after | Max drawdown before | after | Most profitable size before (net $/day) | after |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `vend1h_Trend_MNQ` | 2,374 / 2,375 | 3.32 | 3.25 | 0.469 | 0.460 | 3,873 | 3,871 | 3 (5.54) | 3 (5.49) |
| `vend1h_Trend_NQ` | 2,500 / 2,500 | 50.08 | 49.41 | 0.716 | 0.707 | 35,723 | 35,653 | 5 (112.88) | 5 (109.51) |
| `vend1h_Momentum_NQ` | 1,099 / 1,099 | 41.87 | 41.55 | 0.813 | 0.807 | 49,291 | 49,261 | 11 (206.34) | 11 (202.47) |
| `fin1_Momentum_s1_NQ` | 1,109 / 1,109 | 46.58 | 46.59 | 0.737 | 0.737 | 48,663 | 48,643 | 14 (259.12) | 14 (263.44) |
| `fin1_Momentum_s1_ES` | 1,044 / 1,044 | 0.38 | 0.45 | 0.012 | 0.014 | 22,280 | 22,280 | 1 (0.38) | 1 (0.45) |
| `fin1_Trend_s1_NQ` | 2,291 / 2,291 | 39.32 | 38.93 | 0.421 | 0.417 | 47,566 | 47,536 | 4 (74.04) | 4 (72.81) |
| `vend1h_Impulse_MES` | 1,054 / 1,055 | -1.71 | -1.75 | -0.270 | -0.277 | 5,410 | 5,410 | 0 (0.00) | 0 (0.00) |
| `vend1h_Range_NQ` | 7,367 / 7,367 | 62.85 | 64.51 | 0.491 | 0.504 | 102,736 | 101,356 | 1 (62.85) | 1 (64.51) |
| `par2_Strategy115Optimized_NQ` | 2,236 / 2,236 | 9.51 | 9.54 | 0.091 | 0.092 | 58,715 | 58,715 | 1 (9.51) | 1 (9.54) |
| `vend1h_TS4_NQ` | 3,003 / 3,003 | 11.39 | 9.19 | 0.310 | 0.236 | 18,336 | 26,847 | 1 (11.39) | 1 (9.19) |

The largest change in dollars is `vend1h_TS4_NQ`: a target reached in the minute of its own entry is no longer credited with a passive
fill. `vend1h_Trend_MNQ` has one trade more after the repair; the repaired library reports one fill of that run priced with the fallback
forecast (`forecast_fallback_fills` = 1), which the earlier code left out.
