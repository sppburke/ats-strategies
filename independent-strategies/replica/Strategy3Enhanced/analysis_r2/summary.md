| Risk / collision | Extra / missed next entries | Exact runs with bars |
|---|---:|---:|
| R0/C0 | 1766 / 44 | 6/17 |
| R0/C10 | 1749 / 3 | 12/17 |
| R1/C10 | 7 / 20 | 14/17 |
| R2/C10 | 1687 / 4 | 12/17 |
| R3/C10 | 7 / 20 | 14/17 |
| R4/C10 | 6 / 26 | 14/17 |
| R5/C10 | 1748 / 3 | 12/17 |
| R6/C10 | 7 / 1 | 16/17 |
| R7/C10 | 1749 / 3 | 12/17 |
| R8/C10 | 6 / 1 | 16/17 |
| R6/C0 | 24 / 42 | 7/17 |
| R6/C1 | 403 / 1 | 2/17 |
| R6/C2 | 192 / 29 | 2/17 |
| R6/C3 | 39 / 1 | 12/17 |
| R6/C4 | 388 / 42 | 2/17 |
| R6/C5 | 324 / 1 | 2/17 |
| R6/C6 | 75 / 36 | 3/17 |
| R6/C7 | 352 / 7 | 2/17 |
| R6/C8 | 24 / 1 | 13/17 |
| R6/C9 | 32 / 1 | 12/17 |
| R6/C11 | 7 / 356 | 2/17 |

F0 {'simulated': 120553, 'oracle': 120325, 'extra': 497, 'missing': 269}
F1 {'simulated': 120327, 'oracle': 120325, 'extra': 4, 'missing': 2}
F2 {'simulated': 120328, 'oracle': 120325, 'extra': 7, 'missing': 4}
F3 {'simulated': 120327, 'oracle': 120325, 'extra': 3, 'missing': 1}

| Native run | Market / bar interval | Oracle rows | Old native extra / missing | Revised replay extra / missing | Expected |
|---|---|---:|---:|---:|---|
| v3_0 | NQ 88m | 10,533 | 0 / 0 | 0 / 0 | identical |
| v3_1 | NQ 30m | 13,134 | 0 / 0 | 0 / 0 | identical |
| v3_2 | NQ 60m | 7,699 | 0 / 0 | 0 / 0 | identical |
| v3_3 | NQ 88m | 1,428 | 0 / 0 | 0 / 0 | identical |
| v3_4 | NQ 88m | 10,533 | 0 / 0 | 0 / 0 | identical |
| v3_5 | 6B 88m | 4,228 | 0 / 0 | ledger check | identical |
| v3_6 | 6E 88m | 5,157 | 2 / 1 | 0 / 0 † | identical |
| v3_7 | 6J 88m | 4,295 | 1 / 3 | 0 / 0 † | identical |
| v3_8 | CL 88m | 6,652 | 0 / 1 | 0 / 0 † | identical |
| v3_9 | ES 88m | 6,084 | 0 / 5 | 0 / 0 † | identical |
| v3_10 | GC 88m | 7,360 | 0 / 3 | 0 / 0 | identical |
| v3_11 | HG 88m | 4,842 | 135 / 1 | 0 / 0 † | identical |
| v3_12 | NG 88m | 5,868 | 4 / 5 | 3 / 1 † | 3 extra / 1 missing |
| v3_13 | NQ 88m | 10,533 | 0 / 0 | 0 / 0 | identical |
| v3_14 | RTY 88m | 9,179 | 0 / 9 | 0 / 0 | identical |
| v3_15 | SI 88m | 3,619 | 527 / 4 | 0 / 0 | identical |
| v3_16 | YM 88m | 9,520 | 0 / 12 | 0 / 0 † | identical |
| v3_17 | ZB 88m | 3,588 | 0 / 0 | ledger check | identical |
| v3_18 | ZC 88m | 3,637 | 0 / 0 | ledger check | identical |
| v3_19 | ZN 88m | 3,686 | 0 / 0 | ledger check | identical |
| v3_20 | ZS 88m | 3,899 | 0 / 0 | ledger check | identical |
| v3_21 | ZW 88m | 3,914 | 0 / 1 | 0 / 0 † | identical |
