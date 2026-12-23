# V1 decision report

MNQ VORB + VBreak2, `v48` evaluations and `v9` funded accounts, 1,000 resampled eras per cell. Money is after-tax, bank-settled US dollars per fleet per year.

## 1. Verdicts

| Question | 10 slots, both firms | 5 slots, lucid | 5 slots, boxcar | Lead alternative | Its gain, 2020-2023 / 2024-2026 | Why |
| --- | --- | --- | --- | --- | --- | --- |
| Q1. Payout and reserve policy | `INSUFFICIENT_EVIDENCE` | `INSUFFICIENT_EVIDENCE` | `INSUFFICIENT_EVIDENCE` | `fixed_0_r2000` | +2,159 / +2,398 | 2020-2023 L=21: gain is below delta_min or not significant; 2020-2023 L=63: gain is below delta_min or not significant |
| Q2. Stuck funded account | `KEEP` | `KEEP` | `KEEP` | `0.25/fixed_$400` | +22 / +110 | 2020-2023 L=21: 90% CI ends below delta_min; 2020-2023 L=63: 90% CI ends below delta_min |
| Q3. Execution cost | `INSUFFICIENT_EVIDENCE` | `INSUFFICIENT_EVIDENCE` | `INSUFFICIENT_EVIDENCE` | none | n/a | live slippage is unmeasured: 0 of 30 v48 trades, UNCALIBRATED |

The 10-slot column is the headline. `KEEP` means every alternative failed an interval, a stress or a safety check. `INSUFFICIENT_EVIDENCE` means at least one is still open, so the baseline stays. `CHANGE (PROVISIONAL_RETROSPECTIVE)` means one passed every test, on history that earlier work had already seen.

The gain required (`delta_min`) follows SPEC 5.4: 500/yr per 5-slot firm (1,000/yr combined, $100/slot/yr) for Q1, and 1,250/yr per 5-slot firm (2,500/yr combined, $250/slot/yr) for Q2.

Nothing here authorizes a live change. Gate B is `PASS`, and live fills are `UNCALIBRATED` with 0 of 30 v48 trades.

## 2. Gates

| Gate | Status | Evidence |
| --- | --- | --- |
| A. C# and Python agree | `PASS` | 0 differences in 373,760 fields, 12 comparisons |
| B. Windows NT8 agrees | `PASS` | a7_box_provenance: PASS; v48_bar_linkage: PASS; v48_meta: PASS; v48_output: PASS; v48_trade_parity: PASS; v9_bar_linkage: PASS; v9_meta: PASS; v9_output: PASS; v9_payout_parity: PASS; v9_trade_parity: PASS |
| C. The two bar series agree | `PASS` | 1,714 shared sessions. Same minute and side on shared signal days: VORB 1,380 of 1,477, VBreak2 1,173 of 1,182. January to May 2026: 3 VORB signals differ, and 23 of 101 per-contract aligned opens are more than a tick apart |
| D. TBBO and live fills | `UNCALIBRATED` | A one-second bucket held a later quote on 95 of 96 entries and 96 of 96 covers. Feed delay median 0.28 ms (p95 2.26 ms). Live v48 trades: 0 of 30 |

| Gate A comparison | Status | Rows | Fields | Differences |
| --- | --- | --- | --- | --- |
| v3_cs_vs_ref | `PASS` | 3,853 | 53,942 | 0 |
| v3_py_vs_cs | `PASS` | 3,853 | 53,942 | 0 |
| v5_cs_trades_vs_ref | `PASS` | 3,173 | 38,076 | 0 |
| v5_cs_payouts_vs_ref | `PASS` | 45 | 180 | 0 |
| v5_py_trades_vs_cs | `PASS` | 3,173 | 44,422 | 0 |
| v5_py_payouts_vs_cs | `PASS` | 45 | 180 | 0 |
| v48_nt_backadj_py_vs_cs | `PASS` | 3,542 | 49,588 | 0 |
| v9_nt_backadj_py_trades_vs_cs | `PASS` | 3,110 | 43,540 | 0 |
| v9_nt_backadj_py_payouts_vs_cs | `PASS` | 44 | 176 | 0 |
| v48_unadj_dev_py_vs_cs | `PASS` | 3,340 | 46,760 | 0 |
| v9_unadj_dev_py_trades_vs_cs | `PASS` | 3,057 | 42,798 | 0 |
| v9_unadj_dev_py_payouts_vs_cs | `PASS` | 39 | 156 | 0 |

## 3. Q1: payout and reserve policy

The baseline `fixed_2000_r500` follows PLAN's payout-5 drain setup (keeps 2,000 at payouts 1 to 4, drains at payout 5, requests from 500). `fixed_2000_no_p5_drain` keeps 2,000 at payout 5 as well, matching unmodified `v9`. All 21 policies are in `q1_results.json`.

| Fleet | Verdict | Gain required | Lead alternative | Grid neighbors hold | Why |
| --- | --- | --- | --- | --- | --- |
| lucid | `INSUFFICIENT_EVIDENCE` | 500 | `fixed_0_rmax` | yes | 2020-2023 L=21: gain is below delta_min or not significant; 2020-2023 L=63: gain is below delta_min or not significant |
| boxcar | `INSUFFICIENT_EVIDENCE` | 500 | `fixed_0_rmax` | yes | 2020-2023 L=21: gain is below delta_min or not significant; 2020-2023 L=63: gain is below delta_min or not significant |
| combined | `INSUFFICIENT_EVIDENCE` | 1,000 | `fixed_0_r2000` | yes | 2020-2023 L=21: gain is below delta_min or not significant; 2020-2023 L=63: gain is below delta_min or not significant |

**2020-2023**, 10 slots, `unadj_dev`, 1.00 per round trip, no slippage:

| Policy | Net cash | Gain, L=21 [90% CI] | Gain, L=63 [90% CI] | Adjusted p, L=21 / 63 | Adjusted lower bound, L=21 / 63 | P(ruin) | Worst-5% outlay |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `fixed_2000_r500` | 3,236 | baseline | n/a | n/a | n/a | 0.1% | 3,032 |
| `fixed_0_r2000` | 5,396 | +2,159 [-1,118, +6,896] | +2,105 [-1,497, +7,360] | 0.579 / 0.596 | -4,367 / -5,169 | 0.1% | 2,580 |
| `fixed_0_rmax` | 5,457 | +2,221 [-1,059, +7,107] | +2,183 [-1,496, +7,560] | 0.574 / 0.596 | -4,337 / -5,222 | 0.1% | 2,664 |
| `fixed_0_r1500` | 5,167 | +1,931 [-1,437, +6,246] | +1,727 [-2,369, +6,474] | 0.600 / 0.651 | -4,422 / -5,436 | 0.1% | 2,776 |
| `dynamic_0_1k_0_r1500` | 4,835 | +1,598 [-1,733, +6,002] | +1,377 [-2,625, +6,307] | 0.635 / 0.670 | -4,361 / -5,498 | 0.2% | 2,972 |
| `dynamic_0_1k_0_rmax` | 4,769 | +1,532 [-1,576, +5,577] | +1,388 [-2,313, +6,042] | 0.635 / 0.670 | -4,302 / -5,133 | 0.1% | 2,832 |
| `fixed_2000_no_p5_drain` | 3,213 | -24 [-137, +0] | -27 [-136, +0] | 0.942 / 0.956 | -173 / -197 | 0.1% | 3,032 |

**2024-2026**, 10 slots, `unadj_dev`, 1.00 per round trip, no slippage:

| Policy | Net cash | Gain, L=21 [90% CI] | Gain, L=63 [90% CI] | Adjusted p, L=21 / 63 | Adjusted lower bound, L=21 / 63 | P(ruin) | Worst-5% outlay |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `fixed_2000_r500` | 3,947 | baseline | n/a | n/a | n/a | 0.1% | 3,039 |
| `fixed_0_r2000` | 6,344 | +2,398 [-1,629, +8,985] | +1,652 [-1,668, +7,063] | 0.604 / 0.666 | -7,355 / -6,270 | 0.1% | 2,809 |
| `fixed_0_rmax` | 6,469 | +2,522 [-1,406, +9,452] | +1,669 [-1,715, +7,403] | 0.600 / 0.668 | -7,503 / -6,396 | 0.1% | 2,894 |
| `fixed_0_r1500` | 5,985 | +2,038 [-2,747, +8,012] | +1,544 [-2,408, +7,122] | 0.628 / 0.940 | -7,103 / -6,729 | 0.0% | 2,976 |
| `dynamic_0_1k_0_r1500` | 5,479 | +1,532 [-2,922, +7,485] | +1,018 [-2,913, +5,583] | 0.926 / 0.952 | -7,026 / -6,461 | 0.1% | 3,231 |
| `dynamic_0_1k_0_rmax` | 5,727 | +1,780 [-1,983, +7,425] | +1,171 [-1,808, +5,762] | 0.643 / 0.948 | -6,895 / -5,902 | 0.1% | 3,109 |
| `fixed_2000_no_p5_drain` | 3,873 | -73 [-323, +0] | -46 [-214, +0] | 0.936 / 0.957 | -438 / -271 | 0.1% | 3,039 |

**End-of-horizon balances & rebuy draw (2020-2023 / 2024-2026)**, 10 slots, `unadj_dev`:

| Policy | Pending receivables | Unused tickets | Retained equity | Peak 20s rebuy draw |
| --- | --- | --- | --- | --- |
| `fixed_2000_r500` | 159 / 165 | 15.7 / 13.1 | 8,691 / 7,636 | 554 / 520 |
| `fixed_0_r2000` | 199 / 217 | 17.6 / 15.6 | 7,701 / 7,434 | 575 / 560 |

**`fixed_0_r2000` in each friction world**, 10 slots, L=21:

| Series | World | Gain, 2020-2023 [90% CI] | Gain, 2024-2026 [90% CI] | Net cash, both eras |
| --- | --- | --- | --- | --- |
| `unadj_dev` | base | +2,159 [-1,118, +6,896] | +2,398 [-1,629, +8,985] | 5,396 / 6,344 |
| `unadj_dev` | all_in_2.00 | +1,623 [-1,093, +5,971] | +1,840 [-1,485, +7,395] | 3,858 / 4,910 |
| `unadj_dev` | all_in_3.30 | +1,252 [-829, +5,111] | +1,453 [-1,261, +6,515] | 2,394 / 3,351 |
| `unadj_dev` | half_edge | +903 [-704, +4,075] | +608 [-1,115, +4,188] | 1,137 / 753 |
| `unadj_dev` | half_edge_2.00 | +687 [-634, +3,298] | +449 [-986, +3,272] | 484 / 217 |
| `unadj_dev` | track2_2tick | +1,251 [-938, +4,881] | +1,467 [-1,473, +6,640] | 2,708 / 3,801 |
| `unadj_dev` | track2_4tick | +760 [-887, +4,053] | +991 [-1,314, +5,575] | 1,071 / 2,015 |
| `nt_backadj` | base | +2,521 [-1,161, +7,938] | +2,817 [-1,497, +9,806] | 6,935 / 7,335 |
| `nt_backadj` | all_in_2.00 | +2,165 [-747, +7,064] | +2,226 [-1,741, +8,277] | 5,232 / 5,817 |
| `nt_backadj` | all_in_3.30 | +1,676 [-727, +5,888] | +1,883 [-1,510, +8,144] | 3,526 / 4,391 |
| `nt_backadj` | half_edge | +999 [-681, +4,100] | +787 [-1,121, +4,824] | 1,523 / 1,046 |
| `nt_backadj` | half_edge_2.00 | +701 [-819, +3,443] | +573 [-1,028, +4,438] | 752 / 469 |
| `nt_backadj` | track2_2tick | +1,876 [-804, +6,682] | +1,926 [-1,672, +8,040] | 4,152 / 4,840 |
| `nt_backadj` | track2_4tick | +1,084 [-852, +4,569] | +1,312 [-1,295, +6,177] | 1,989 / 2,871 |

**`fixed_0_r2000` over real calendar years**, 10 slots, `unadj_dev`:

| Era | `N_years` | `N_eff` | Gain by independent year | Gain by volatility, low / mid / high |
| --- | --- | --- | --- | --- |
| 2020-2023 | 3 | 16.1 | 2020-05-26: +459, 2021-05-18: -12,937, 2022-05-09: +5,413 | +2,991 / +1,626 / +4,255 |
| 2024-2026 | 2 | 12.6 | 2024-01-02: -4,014, 2024-12-20: +0 | +825 / +918 / +361 |

**What half edge really removed.** The shift moves the stop and target too, so the cut is measured, not assumed to be 50%. `full-dev` includes the unshifted weeks of 2019.

| Series | Era | Sleeve | Trades | Points per trade, full edge | Half edge | Haircut, % |
| --- | --- | --- | --- | --- | --- | --- |
| `unadj_dev` | 2020-2023 | VORB | 818 | 8.56 | 6.13 | 28 |
| `unadj_dev` | 2020-2023 | VBreak2 | 1,527 | 4.66 | 3.42 | 26 |
| `unadj_dev` | 2024-2026 | VORB | 578 | 10.96 | 6.64 | 39 |
| `unadj_dev` | 2024-2026 | VBreak2 | 1,205 | 3.76 | 1.82 | 52 |
| `unadj_dev` | full-dev | VORB | 1,496 | 9.21 | 6.21 | 33 |
| `unadj_dev` | full-dev | VBreak2 | 2,914 | 4.21 | 2.76 | 34 |
| `nt_backadj` | 2020-2023 | VORB | 811 | 10.14 | 6.97 | 31 |
| `nt_backadj` | 2020-2023 | VBreak2 | 1,502 | 4.79 | 3.53 | 26 |
| `nt_backadj` | 2024-2026 | VORB | 569 | 12.83 | 7.87 | 39 |
| `nt_backadj` | 2024-2026 | VBreak2 | 1,186 | 3.62 | 1.76 | 51 |
| `nt_backadj` | full-dev | VORB | 1,479 | 10.58 | 6.94 | 34 |
| `nt_backadj` | full-dev | VBreak2 | 2,868 | 4.23 | 2.81 | 34 |

## 4. Q2: stuck funded account

**What v9 does today.** One funded account per start, from every session with a full year left in its era. A block means the 20% rule refused a one-micro trade. The last column compares accounts blocked at least once with the rest. It shows who gets stuck, not what unblocking would earn, which the grid below tests.

| Series | Era | Starts | VORB blocked, % | Both blocked, % | Recovered, % of blocked | Retired below 400, % | Inactive, % | Five payouts, % | Sessions blocked, mean | Kept, blocked / never blocked | Difference |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `unadj_dev` | 2020-2023 | 680 | 42.2 | 19.7 | 99.7 | 7.5 | 9.4 | 34.4 | 5.4 | 1,783 / 6,408 | -4,625 |
| `unadj_dev` | 2024-2026 | 417 | 52.8 | 39.8 | 92.3 | 18.7 | 11.8 | 12.0 | 5.7 | 998 / 5,093 | -4,095 |
| `nt_backadj` | 2020-2023 | 674 | 2.4 | 0.3 | 87.5 | 0.3 | 0.0 | 52.4 | 0.1 | 1,023 / 6,231 | -5,208 |
| `nt_backadj` | 2024-2026 | 413 | 46.0 | 10.2 | 83.7 | 18.9 | 2.4 | 26.4 | 2.3 | 2,455 / 6,250 | -3,795 |

**The 15 cells.** A name is the share of room one micro may risk, then the retirement rule. The baseline is `0.20/fixed_$400`.

| Fleet | Verdict | Gain required | Lead alternative | Grid neighbors hold | Why |
| --- | --- | --- | --- | --- | --- |
| lucid | `KEEP` | 1,250 | `0.33/fixed_$400` | no | 2020-2023 L=21: 90% CI ends below delta_min; 2020-2023 L=63: 90% CI ends below delta_min |
| boxcar | `KEEP` | 1,250 | `0.33/fixed_$400` | no | 2020-2023 L=21: 90% CI ends below delta_min; 2020-2023 L=63: 90% CI ends below delta_min |
| combined | `KEEP` | 2,500 | `0.25/fixed_$400` | no | 2020-2023 L=21: 90% CI ends below delta_min; 2020-2023 L=63: 90% CI ends below delta_min |

**2020-2023**, 10 slots, `unadj_dev`, 1.00 per round trip, no slippage:

| Policy | Net cash | Gain, L=21 [90% CI] | Gain, L=63 [90% CI] | Adjusted p, L=21 / 63 | Adjusted lower bound, L=21 / 63 | P(ruin) | Worst-5% outlay |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `0.20/fixed_$400` | 3,236 | baseline | n/a | n/a | n/a | 0.1% | 3,032 |
| `0.25/fixed_$400` | 3,258 | +22 [-675, +812] | -97 [-1,023, +532] | 0.920 / 0.974 | -914 / -1,002 | 0.1% | 3,099 |
| `0.33/fixed_$400` | 3,249 | +13 [-747, +803] | -98 [-1,073, +501] | 0.920 / 0.974 | -831 / -982 | 0.2% | 3,136 |
| `1.00/fixed_$400` | 3,246 | +10 [-711, +803] | -102 [-1,095, +517] | 0.920 / 0.974 | -877 / -999 | 0.2% | 3,139 |
| `0.20/fixed_$750` | 2,896 | -341 [-2,103, +846] | -419 [-2,302, +632] | 0.954 / 0.974 | -1,883 / -1,826 | 0.4% | 3,646 |
| `0.25/fixed_$750` | 2,854 | -383 [-2,209, +843] | -435 [-2,373, +634] | 0.954 / 0.974 | -1,997 / -1,880 | 0.4% | 3,671 |
| `0.33/fixed_$750` | 2,853 | -383 [-2,209, +843] | -433 [-2,373, +634] | 0.954 / 0.974 | -1,986 / -1,876 | 0.4% | 3,671 |
| `1.00/fixed_$750` | 2,853 | -383 [-2,209, +843] | -433 [-2,373, +634] | 0.954 / 0.974 | -1,986 / -1,876 | 0.4% | 3,671 |
| `0.25/scaled_5x_vorb_risk` | 2,995 | -241 [-1,556, +676] | -398 [-1,985, +400] | 0.954 / 0.974 | -1,627 / -1,653 | 0.4% | 3,540 |
| `0.33/scaled_5x_vorb_risk` | 2,995 | -241 [-1,556, +676] | -398 [-1,985, +400] | 0.954 / 0.974 | -1,627 / -1,653 | 0.4% | 3,540 |
| `1.00/scaled_5x_vorb_risk` | 2,995 | -241 [-1,556, +676] | -398 [-1,985, +400] | 0.954 / 0.974 | -1,627 / -1,653 | 0.4% | 3,540 |
| `0.20/scaled_5x_vorb_risk` | 2,995 | -241 [-1,556, +676] | -398 [-1,985, +400] | 0.954 / 0.974 | -1,627 / -1,653 | 0.4% | 3,540 |
| `0.00/fixed_$400` | 1,336 | -1,901 [-7,222, +1,164] | -2,251 [-7,871, +924] | 0.954 / 0.974 | -5,528 / -5,857 | 0.1% | 2,972 |
| `0.00/fixed_$750` | 1,322 | -1,914 [-7,222, +1,164] | -2,270 [-7,873, +910] | 0.954 / 0.974 | -5,544 / -5,868 | 0.0% | 2,967 |
| `0.00/scaled_5x_vorb_risk` | 1,321 | -1,916 [-7,235, +1,163] | -2,255 [-7,871, +939] | 0.954 / 0.974 | -5,551 / -5,861 | 0.1% | 2,986 |

**2024-2026**, 10 slots, `unadj_dev`, 1.00 per round trip, no slippage:

| Policy | Net cash | Gain, L=21 [90% CI] | Gain, L=63 [90% CI] | Adjusted p, L=21 / 63 | Adjusted lower bound, L=21 / 63 | P(ruin) | Worst-5% outlay |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `0.20/fixed_$400` | 3,947 | baseline | n/a | n/a | n/a | 0.1% | 3,039 |
| `0.25/fixed_$400` | 4,056 | +110 [-1,289, +1,979] | +375 [-967, +2,700] | 0.929 / 0.714 | -1,841 / -2,253 | 0.1% | 3,169 |
| `0.33/fixed_$400` | 4,096 | +150 [-1,619, +2,321] | +580 [-857, +3,367] | 0.929 / 0.672 | -2,121 / -2,307 | 0.2% | 3,035 |
| `1.00/fixed_$400` | 4,138 | +192 [-1,513, +2,432] | +617 [-936, +3,382] | 0.922 / 0.663 | -2,202 / -2,275 | 0.3% | 3,199 |
| `0.20/fixed_$750` | 3,603 | -344 [-2,726, +1,346] | -134 [-2,126, +1,889] | 0.954 / 0.909 | -2,797 / -2,752 | 0.6% | 3,634 |
| `0.25/fixed_$750` | 3,620 | -327 [-2,870, +1,755] | +166 [-1,763, +2,727] | 0.954 / 0.769 | -2,909 / -2,636 | 0.6% | 3,830 |
| `0.33/fixed_$750` | 3,744 | -203 [-2,543, +1,917] | +372 [-1,481, +3,304] | 0.954 / 0.714 | -2,848 / -2,689 | 0.4% | 3,650 |
| `1.00/fixed_$750` | 3,744 | -203 [-2,543, +1,917] | +372 [-1,481, +3,304] | 0.954 / 0.714 | -2,848 / -2,689 | 0.4% | 3,650 |
| `0.25/scaled_5x_vorb_risk` | 3,246 | -701 [-4,053, +1,328] | -168 [-2,421, +2,273] | 0.954 / 0.909 | -3,661 / -3,102 | 0.9% | 3,982 |
| `0.33/scaled_5x_vorb_risk` | 3,246 | -701 [-4,053, +1,328] | -168 [-2,421, +2,273] | 0.954 / 0.909 | -3,661 / -3,102 | 0.9% | 3,982 |
| `1.00/scaled_5x_vorb_risk` | 3,246 | -701 [-4,053, +1,328] | -168 [-2,421, +2,273] | 0.954 / 0.909 | -3,661 / -3,102 | 0.9% | 3,982 |
| `0.20/scaled_5x_vorb_risk` | 3,235 | -712 [-4,053, +1,328] | -173 [-2,421, +2,273] | 0.954 / 0.909 | -3,673 / -3,107 | 0.9% | 3,982 |
| `0.00/fixed_$400` | -75 | -4,022 [-12,329, +409] | -3,427 [-10,830, +308] | 0.954 / 0.909 | -10,826 / -10,336 | 0.1% | 2,772 |
| `0.00/fixed_$750` | -80 | -4,027 [-12,329, +403] | -3,431 [-10,830, +298] | 0.954 / 0.909 | -10,824 / -10,337 | 0.1% | 2,774 |
| `0.00/scaled_5x_vorb_risk` | -82 | -4,029 [-12,329, +409] | -3,432 [-10,933, +308] | 0.954 / 0.909 | -10,839 / -10,348 | 0.0% | 2,781 |

**End-of-horizon balances & rebuy draw (2020-2023 / 2024-2026)**, 10 slots, `unadj_dev`:

| Policy | Pending receivables | Unused tickets | Retained equity | Peak 20s rebuy draw |
| --- | --- | --- | --- | --- |
| `0.20/fixed_$400` | 159 / 165 | 15.7 / 13.1 | 8,691 / 7,636 | 554 / 520 |
| `0.25/fixed_$400` | 167 / 178 | 15.5 / 12.9 | 8,655 / 7,790 | 568 / 541 |

**`0.25/fixed_$400` in each friction world**, 10 slots, L=21:

| Series | World | Gain, 2020-2023 [90% CI] | Gain, 2024-2026 [90% CI] | Net cash, both eras |
| --- | --- | --- | --- | --- |
| `unadj_dev` | base | +22 [-675, +812] | +110 [-1,289, +1,979] | 3,258 / 4,056 |
| `unadj_dev` | all_in_2.00 | +8 [-649, +736] | +92 [-1,283, +1,855] | 2,244 / 3,163 |
| `unadj_dev` | all_in_3.30 | -3 [-690, +691] | +115 [-1,022, +1,798] | 1,139 / 2,013 |
| `unadj_dev` | half_edge | -5 [-589, +584] | +4 [-943, +908] | 229 / 149 |
| `unadj_dev` | half_edge_2.00 | -23 [-563, +493] | +12 [-737, +903] | -226 / -221 |
| `unadj_dev` | track2_2tick | -5 [-595, +669] | +47 [-1,229, +1,532] | 1,452 / 2,381 |
| `unadj_dev` | track2_4tick | -12 [-511, +587] | +108 [-917, +1,520] | 299 / 1,131 |
| `nt_backadj` | base | +13 [-547, +590] | +214 [-1,080, +2,195] | 4,428 / 4,731 |
| `nt_backadj` | all_in_2.00 | +20 [-488, +646] | +238 [-1,086, +2,311] | 3,088 / 3,829 |
| `nt_backadj` | all_in_3.30 | +23 [-607, +708] | +126 [-887, +1,727] | 1,872 / 2,634 |
| `nt_backadj` | half_edge | -14 [-504, +467] | +40 [-745, +1,118] | 511 / 299 |
| `nt_backadj` | half_edge_2.00 | -4 [-461, +458] | +56 [-679, +1,007] | 47 / -48 |
| `nt_backadj` | track2_2tick | -5 [-671, +668] | +238 [-888, +2,359] | 2,271 / 3,152 |
| `nt_backadj` | track2_4tick | +16 [-492, +598] | +153 [-728, +1,511] | 921 / 1,713 |

**`0.25/fixed_$400` over real calendar years**, 10 slots, `unadj_dev`:

| Era | `N_years` | `N_eff` | Gain by independent year | Gain by volatility, low / mid / high |
| --- | --- | --- | --- | --- |
| 2020-2023 | 3 | 45.8 | 2020-05-26: +0, 2021-05-18: +396, 2022-05-09: +0 | -971 / -116 / +18 |
| 2024-2026 | 2 | 56.5 | 2024-01-02: +0, 2024-12-20: +156 | +179 / +194 / +322 |

## 5. Q3: execution cost

The Q1 production baseline (`fixed_2000_r500`, draining on payout 5) on `unadj_dev`, L=21. Paired values read 2020-2023 / 2024-2026. Pass rate and ruin are for 10 slots.

**Track 1: all-in dollars per round trip, no extra slippage.**

| Fee | Edge | lucid cash | boxcar cash | combined cash | combined cash, `nt_backadj` | Pass rate | P(ruin) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1.00 | full | 1,929 / 2,096 | 1,982 / 2,147 | 3,236 / 3,947 | 4,414 / 4,518 | 46.7% / 49.1% | 0.1% / 0.1% |
| 1.00 | half | 234 / 65 | 286 / 115 | 234 / 145 | 525 / 259 | 43.2% / 44.1% | 0.2% / 0.2% |
| 1.50 | full | 1,613 / 1,892 | 1,665 / 1,944 | 2,671 / 3,427 | 3,770 / 3,986 | 46.8% / 48.6% | 0.1% / 0.1% |
| 1.50 | half | 54 / -47 | 106 / 2 | -20 / -56 | 263 / 90 | 43.3% / 44.4% | 0.3% / 0.3% |
| 2.00 | full | 1,400 / 1,718 | 1,452 / 1,770 | 2,236 / 3,070 | 3,068 / 3,591 | 46.2% / 48.3% | 0.1% / 0.2% |
| 2.00 | half | -94 / -189 | -44 / -139 | -203 / -232 | 51 / -104 | 43.2% / 43.8% | 0.2% / 0.2% |
| 2.90 | full | 965 / 1,292 | 1,017 / 1,344 | 1,453 / 2,172 | 2,171 / 2,858 | 45.8% / 47.5% | 0.2% / 0.2% |
| 2.90 | half | -350 / -386 | -301 / -337 | -505 / -491 | -343 / -377 | 42.9% / 43.2% | 0.3% / 0.3% |
| 3.30 | full | 804 / 1,125 | 855 / 1,177 | 1,142 / 1,898 | 1,849 / 2,508 | 46.0% / 47.5% | 0.2% / 0.1% |
| 3.30 | half | -435 / -470 | -387 / -422 | -592 / -574 | -483 / -488 | 42.6% / 43.5% | 0.1% / 0.1% |

**Track 2: a 1.00 fee plus ticks on every market and stop order.** Targets are limit orders and do not slip, so a rung costs less than twice its ticks per round trip. `ticks_26_vorb` puts 26 ticks on VORB entry only (0 on VORB exit/stop and 0 on VBreak2, matching R173's p90 VORB-entry stress).

| Rung | Ticks per round trip | lucid cash | boxcar cash | combined cash | combined cash, `nt_backadj` | Pass rate | P(ruin) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `ticks_0` | 0.0 / 0.0 | 1,929 / 2,096 | 1,982 / 2,147 | 3,236 / 3,947 | 4,414 / 4,518 | 46.7% / 49.1% | 0.1% / 0.1% |
| `ticks_1` | 1.7 / 1.6 | 1,482 / 1,847 | 1,534 / 1,899 | 2,422 / 3,337 | 3,187 / 3,834 | 46.0% / 48.6% | 0.2% / 0.1% |
| `ticks_2` | 3.3 / 3.2 | 977 / 1,400 | 1,029 / 1,452 | 1,457 / 2,334 | 2,277 / 2,914 | 45.7% / 47.5% | 0.2% / 0.1% |
| `ticks_3` | 5.0 / 4.8 | 665 / 994 | 718 / 1,046 | 923 / 1,591 | 1,620 / 2,277 | 45.3% / 46.3% | 0.2% / 0.1% |
| `ticks_4` | 6.6 / 6.4 | 239 / 665 | 291 / 717 | 311 / 1,023 | 905 / 1,559 | 45.0% / 45.4% | 0.4% / 0.2% |
| `ticks_6` | 10.0 / 9.7 | -242 / 224 | -192 / 275 | -352 / 344 | 109 / 942 | 43.6% / 45.1% | 0.4% / 0.2% |
| `ticks_8` | 13.3 / 13.0 | -559 / -284 | -510 / -233 | -719 / -348 | -492 / -148 | 43.6% / 45.5% | 0.4% / 0.3% |
| `ticks_10` | 16.7 / 16.2 | -797 / -579 | -750 / -529 | -965 / -705 | -793 / -516 | 42.3% / 43.7% | 0.4% / 0.5% |
| `ticks_12` | 20.1 / 19.6 | -967 / -798 | -922 / -749 | -1,086 / -921 | -1,022 / -829 | 40.8% / 42.7% | 0.5% / 0.6% |
| `ticks_26_vorb` | 9.1 / 8.4 | -50 / 384 | -1 / 434 | -107 / 560 | 326 / 823 | 40.5% / 43.7% | 0.2% / 0.1% |

**Operating thresholds.** R173 pauses new evaluations above 10 ticks per average round trip and stops above 15.

| Series | Fleet | Era | Cash halves at | Cash runs out at | At 10 ticks: cash, pass rate, P(ruin) | At 15 ticks: cash, pass rate, P(ruin) |
| --- | --- | --- | --- | --- | --- | --- |
| `unadj_dev` | lucid | 2020-2023 | 3.4 | 8.3 | -244, 44.0%, 0.0% | -677, 43.2%, 0.0% |
| `unadj_dev` | lucid | 2024-2026 | 4.6 | 11.1 | 177, 45.9%, 0.0% | -467, 45.0%, 0.0% |
| `unadj_dev` | boxcar | 2020-2023 | 3.5 | 8.7 | -194, 44.0%, 0.0% | -629, 43.2%, 0.0% |
| `unadj_dev` | boxcar | 2024-2026 | 4.7 | 11.5 | 228, 45.9%, 0.0% | -417, 45.0%, 0.0% |
| `unadj_dev` | combined | 2020-2023 | 3.0 | 8.2 | -354, 43.6%, 0.4% | -841, 43.0%, 0.4% |
| `unadj_dev` | combined | 2024-2026 | 4.0 | 11.3 | 281, 45.2%, 0.2% | -570, 44.4%, 0.4% |
| `nt_backadj` | lucid | 2020-2023 | 4.5 | 10.8 | 111, 44.1%, 0.0% | -493, 43.7%, 0.0% |
| `nt_backadj` | lucid | 2024-2026 | 5.5 | 12.2 | 520, 45.8%, 0.0% | -347, 43.8%, 0.0% |
| `nt_backadj` | boxcar | 2020-2023 | 4.6 | 11.2 | 161, 44.1%, 0.0% | -445, 43.7%, 0.0% |
| `nt_backadj` | boxcar | 2024-2026 | 5.6 | 12.5 | 572, 45.8%, 0.0% | -295, 43.8%, 0.0% |
| `nt_backadj` | combined | 2020-2023 | 3.5 | 10.6 | 108, 43.5%, 0.2% | -640, 42.9%, 0.3% |
| `nt_backadj` | combined | 2024-2026 | 4.9 | 12.5 | 833, 45.5%, 0.4% | -379, 43.5%, 0.6% |

**Observed L1 impact, January to May 2026, `unadj_dev` signals.** Average ticks per round trip for orders the best quote covers, then R173's zone. In brackets: the share of orders covered, and the share that needs deeper book data (`unmodelable_without_MBP10`). The rest had a stale or missing quote. Covered orders met deeper quotes, so their average is not the cost of the others.

| Sleeve | Latency, ms | 1 micros | 5 micros | 20 micros | 40 micros |
| --- | --- | --- | --- | --- | --- |
| VORB | 0 | 2.8 run (74% / 26%) | 3.6 run (32% / 68%) | 2.0 run (1% / 99%) | n/a unmeasured (0% / 100%) |
| VORB | 100 | 5.3 run (82% / 18%) | 10.2 pause (33% / 67%) | n/a unmeasured (1% / 99%) | n/a unmeasured (1% / 99%) |
| VORB | 200 | 7.4 run (77% / 23%) | 8.8 run (36% / 64%) | n/a unmeasured (2% / 98%) | n/a unmeasured (2% / 98%) |
| VORB | 500 | 8.1 run (72% / 28%) | 5.3 run (29% / 71%) | n/a unmeasured (0% / 100%) | n/a unmeasured (0% / 100%) |
| VORB | 650 | 7.4 run (71% / 29%) | 7.6 run (24% / 76%) | n/a unmeasured (0% / 100%) | n/a unmeasured (0% / 100%) |
| VORB | 1000 | 10.6 pause (72% / 28%) | 10.9 pause (28% / 72%) | n/a unmeasured (1% / 99%) | n/a unmeasured (0% / 100%) |
| VORB | 2000 | 8.8 run (76% / 24%) | -0.6 run (29% / 71%) | n/a unmeasured (0% / 100%) | n/a unmeasured (0% / 100%) |
| VBreak2 | 0 | 1.6 run (73% / 27%) | 2.1 run (35% / 65%) | n/a unmeasured (0% / 100%) | n/a unmeasured (0% / 100%) |
| VBreak2 | 100 | 4.0 run (66% / 34%) | 5.5 run (29% / 71%) | n/a unmeasured (0% / 100%) | n/a unmeasured (0% / 100%) |
| VBreak2 | 200 | 5.5 run (77% / 23%) | 6.3 run (39% / 61%) | 10.0 run (0% / 100%) | n/a unmeasured (0% / 100%) |
| VBreak2 | 500 | 5.1 run (77% / 23%) | 6.1 run (37% / 63%) | n/a unmeasured (0% / 100%) | n/a unmeasured (0% / 100%) |
| VBreak2 | 650 | 6.4 run (77% / 23%) | 8.3 run (38% / 62%) | 11.0 pause (1% / 99%) | n/a unmeasured (0% / 100%) |
| VBreak2 | 1000 | 4.5 run (74% / 26%) | 5.3 run (37% / 63%) | n/a unmeasured (0% / 100%) | n/a unmeasured (0% / 100%) |
| VBreak2 | 2000 | 7.4 run (77% / 23%) | 10.7 pause (38% / 62%) | n/a unmeasured (0% / 100%) | n/a unmeasured (0% / 100%) |

**The same quotes leg by leg, one micro.** Ticks, then the first per-side rung at least that bad.

| Sleeve | Latency, ms | Entry median | Entry p90 | Entry p95 | Exit median | Exit p90 | Exit p95 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| VORB | 0 | 1.0 (1) | 5.0 (6) | 6.5 (8) | 1.0 (1) | 2.0 (2) | 3.0 (3) |
| VORB | 100 | 3.0 (3) | 16.0 (26) | 19.5 (26) | 1.0 (1) | 3.0 (3) | 5.0 (6) |
| VORB | 200 | 8.0 (8) | 21.1 (26) | 26.0 (n/a) | 0.5 (1) | 4.0 (4) | 5.2 (6) |
| VORB | 500 | 7.0 (8) | 20.0 (26) | 35.0 (n/a) | -0.0 (0) | 6.0 (6) | 7.8 (8) |
| VORB | 650 | 7.0 (8) | 23.3 (26) | 28.6 (n/a) | 1.0 (1) | 6.4 (8) | 9.4 (10) |
| VORB | 1000 | 7.0 (8) | 26.0 (26) | 48.4 (n/a) | 1.0 (1) | 5.0 (6) | 6.1 (8) |
| VORB | 2000 | 8.0 (8) | 30.4 (n/a) | 46.4 (n/a) | 0.5 (1) | 9.7 (10) | 12.0 (12) |
| VBreak2 | 0 | 1.0 (1) | 3.0 (3) | 4.0 (4) | 1.0 (1) | 2.8 (3) | 3.4 (4) |
| VBreak2 | 100 | 1.0 (1) | 8.0 (8) | 11.0 (12) | 2.0 (2) | 8.0 (8) | 10.8 (12) |
| VBreak2 | 200 | 1.0 (1) | 9.0 (10) | 11.1 (12) | 3.0 (3) | 9.9 (10) | 12.9 (n/a) |
| VBreak2 | 500 | 1.0 (1) | 9.0 (10) | 12.0 (12) | 4.0 (4) | 12.0 (12) | 15.3 (n/a) |
| VBreak2 | 650 | 1.0 (1) | 11.9 (12) | 15.4 (n/a) | 4.0 (4) | 12.0 (12) | 19.0 (n/a) |
| VBreak2 | 1000 | 1.0 (1) | 11.0 (12) | 15.8 (n/a) | 3.0 (3) | 13.6 (n/a) | 19.0 (n/a) |
| VBreak2 | 2000 | 1.0 (1) | 15.0 (n/a) | 22.0 (n/a) | 6.0 (6) | 16.9 (n/a) | 24.1 (n/a) |

**Pinned fixtures.** SPD-011 P&L uses 1-minute VORB bracket replay on the exact 48 filled vs 42 missed close-limit signals.

| Fixture | Measured | Published |
| --- | --- | --- |
| SPD-032: entry bucket held a later quote | 95 of 96 | 95 of 96 |
| SPD-032: cover bucket held a later quote | 96 of 96 | 96 of 96 |
| SPD-032: p95 round-trip error, ticks | 13.25 | 13.25 |
| SPD-011: close limits filled | 48 of 90 | 48 of 90 |
| SPD-011: market result when the limit filled, ticks | 22.27 | 19.67 |
| SPD-011: when it missed, ticks | 119.83 | 112.88 |
| SPD-011: missed to filled | 5.38 | 5.74 |

VORB entries out of 87 whose best quote held the whole order at 671 ms / 529.5 ms / both. `burst` is the causal count.

| Depth basis | 1 micros | 5 micros | 20 micros | 40 micros |
| --- | --- | --- | --- | --- |
| `raw` | 87 / 87 / 87 | 31 / 23 / 11 | 0 / 0 / 0 | 0 / 0 / 0 |
| `last_print` | 64 / 70 / 50 | 16 / 16 / 4 | 0 / 0 / 0 | 0 / 0 / 0 |
| `burst` | 64 / 70 / 50 | 16 / 16 / 4 | 0 / 0 / 0 | 0 / 0 / 0 |

## 6. Trials and quarantine

| Item | Value |
| --- | --- |
| Prior trials (`N_prior`) | 36,380 |
| Closed here (`N_new`) | 51 |
| All trials (`N_total`) | 36,431 |
| Registered but still open | 0 |
| Ledger head, SHA-256 | `6f3ea970185c038144f059490c5b42a6d6c913268fc51e5adc41041bf8fe3c01` |
| Code version | `e2545849c01622595fed25f07b238ea1d88ba669` |

| Series | First session | Last session | Sessions |
| --- | --- | --- | --- |
| `unadj_dev` | 2019-05-06 | 2026-07-31 | 1,871 |
| `nt_backadj` | 2019-05-06 | 2026-07-31 | 1,861 |

Q1 to Q3 loaded no session after 2026-07-31, so the holdout from 2026-08-01Z stayed out of them. Gates A and B replay `nt_backadj` through 2026-12-08, for code parity only. Everything from 2019 to 2026 is development data that earlier studies had already used.
