# Fixed readings and scores

The 88-minute column uses the primary local window. The 30- and 60-minute columns use the 300-bar warm-up. Entry scores count the correct next bar and side. Exit scores require the correct name, bar and price.

## First-pass entries

| Reading | Primary 88m | NQ 30m | NQ 60m | Short 88m |
|---|---:|---:|---:|---:|
| E1 slope, reversal, realized gates | 5279/5283 | 13031/13036 | 7598/7598 | 1427/1427 |
| E2 documented pause on all daily closes | 5156/5283 | 12596/13036 | 7367/7598 | 1398/1427 |
| E3 pause counts only trades observable open at a bar close | 5279/5283 | 12961/13036 | 7598/7598 | 1427/1427 |
| E4 pause resets at published window change | 5278/5283 | 12840/13036 | 7586/7598 | 1426/1427 |
| E5 pause counts streak starting with next bar | 5196/5283 | 12634/13036 | 7417/7598 | 1406/1427 |
| E6 flat-only entries | 5268/5283 | 12985/13036 | 7588/7598 | 1427/1427 |
| E7 no realized daily loss gate | 5236/5283 | 12705/13036 | 7443/7598 | 1419/1427 |
| E8 no daily trade cap | 5279/5283 | 12966/13036 | 7598/7598 | 1427/1427 |
| E9 right-closed windows | 5279/5283 | 10733/13036 | 5607/7598 | 1427/1427 |
| E10 PFE sign | 2291/5283 | 6302/13036 | 3484/7598 | 636/1427 |
| E11 PFE slope turns | 1148/5283 | 2750/13036 | 1589/7598 | 282/1427 |
| E12 wait one bar after bracket exit | 2099/5283 | 2944/13036 | 2330/7598 | 557/1427 |
| E13 apply window to fill bar | 2446/5283 | 10055/13036 | 4247/7598 | 683/1427 |
| E14 strict breach of daily limit | 5236/5283 | 12717/13036 | 7443/7598 | 1419/1427 |
| E15 pause for only the next signal bar | 5191/5283 | 12724/13036 | 7432/7598 | 1406/1427 |
| E16 win pause checks brackets only on later bars, plus other closes | 5279/5283 | 12953/13036 | 7598/7598 | 1427/1427 |

## First-pass exits

| Reading | Primary 88m | NQ 30m | NQ 60m | Short 88m |
|---|---:|---:|---:|---:|
| X1 nearest extreme, low on tie | 5277/5283 | 13023/13036 | 7593/7598 | 1425/1428 |
| X2 nearest extreme, high on tie | 5283/5283 | 13036/13036 | 7598/7598 | 1428/1428 |
| X3 stop first | 4206/5283 | 11602/13036 | 6334/7598 | 1052/1428 |
| X4 target first | 3555/5283 | 10252/13036 | 5449/7598 | 861/1428 |
| X5 high first | 3920/5283 | 11048/13036 | 5960/7598 | 955/1428 |
| X6 low first | 3841/5283 | 10806/13036 | 5823/7598 | 958/1428 |
| X7 favorable extreme first on directional candle | 4624/5283 | 12049/13036 | 6753/7598 | 1229/1428 |
| X8 unfavorable extreme first on directional candle | 3137/5283 | 9805/13036 | 5030/7598 | 684/1428 |
| X9 farthest extreme first | 2484/5283 | 8831/13036 | 4190/7598 | 488/1428 |
| X10 from signal close | 1183/5283 | 2809/13036 | 1550/7598 | 211/1428 |
| X11 target fills on touch | 5262/5283 | 12976/13036 | 7564/7598 | 1422/1428 |
| X12 no gap improvement or deterioration | 5277/5283 | 13023/13036 | 7593/7598 | 1425/1428 |
| X13 no bracket on fill bar | 112/5283 | 1155/13036 | 257/7598 | 3/1428 |
| X14 session close at last bar open | 5229/5283 | 12889/13036 | 7548/7598 | 1422/1428 |
| X15 gap stop/target precedes a managed reversal | 5277/5283 | 13023/13036 | 7593/7598 | 1425/1428 |
| X16 closer order level first | 4209/5283 | 11617/13036 | 6338/7598 | 1052/1428 |

## Aligned follow-up entry and free replay

| Reading | Primary conditional | Primary shared / simulated / oracle | 30m conditional | 30m shared / simulated / oracle | 60m conditional | Short 88m conditional |
|---|---:|---:|---:|---:|---:|---:|
| E1 | 5279/5283 | 5283 / 5299 / 5283 | 13033/13037 | 13037 / 13056 / 13037 | 7598/7598 | 1427/1427 |
| E3 | 5279/5283 | 5283 / 5299 / 5283 | 12963/13037 | 12965 / 12984 / 13037 | 7598/7598 | 1427/1427 |
| E16 | 5279/5283 | 5283 / 5299 / 5283 | 12955/13037 | 12950 / 12969 / 13037 | 7598/7598 | 1427/1427 |
| G1 | 5279/5283 | 5279 / 5279 / 5283 | 13001/13037 | 13002 / 13014 / 13037 | 7598/7598 | 1427/1427 |
| G2 | 5275/5283 | 5275 / 5275 / 5283 | 12986/13037 | 12987 / 13000 / 13037 | 7598/7598 | 1427/1427 |
| G3 | 5283/5283 | 5283 / 5283 / 5283 | 13006/13037 | 13008 / 13028 / 13037 | 7598/7598 | 1427/1427 |
| G4 | 5276/5283 | 5280 / 5292 / 5283 | 13022/13037 | 13019 / 13058 / 13037 | 7596/7598 | 1427/1427 |
| G5 | 5283/5283 | 5283 / 5283 / 5283 | 13035/13037 | 13037 / 13040 / 13037 | 7598/7598 | 1427/1427 |
| G6 | 5283/5283 | 5283 / 5283 / 5283 | 13037/13037 | 13037 / 13037 / 13037 | 7598/7598 | 1427/1427 |

## Cross-instrument follow-up

| Instrument | Reading | Conditional decision | Shared / simulated / oracle | Identical trades |
|---|---|---:|---:|---:|
| ES | E1 | 3088/3105 | 3105 / 3139 / 3105 | 3105 |
| ES | E3 | 3087/3105 | 3104 / 3138 / 3105 | 3104 |
| ES | E16 | 3083/3105 | 3100 / 3134 / 3105 | 3099 |
| ES | G1 | 3069/3105 | 3077 / 3101 / 3105 | 3077 |
| ES | G2 | 3034/3105 | 3040 / 3059 / 3105 | 3040 |
| ES | G3 | 3071/3105 | 3079 / 3102 / 3105 | 3079 |
| ES | G4 | 3047/3105 | 3058 / 3117 / 3105 | 3058 |
| ES | G5 | 3093/3105 | 3102 / 3118 / 3105 | 3102 |
| ES | G6 | 3099/3105 | 3101 / 3106 / 3105 | 3101 |
| YM | E1 | 4807/4818 | 4818 / 4840 / 4818 | 4817 |
| YM | E3 | 4807/4818 | 4818 / 4840 / 4818 | 4817 |
| YM | E16 | 4805/4818 | 4816 / 4838 / 4818 | 4815 |
| YM | G1 | 4772/4818 | 4778 / 4790 / 4818 | 4777 |
| YM | G2 | 4744/4818 | 4749 / 4757 / 4818 | 4748 |
| YM | G3 | 4786/4818 | 4792 / 4804 / 4818 | 4791 |
| YM | G4 | 4785/4818 | 4791 / 4806 / 4818 | 4790 |
| YM | G5 | 4803/4818 | 4809 / 4820 / 4818 | 4808 |
| YM | G6 | 4808/4818 | 4809 / 4813 / 4818 | 4808 |
| RTY | E1 | 4121/4126 | 4126 / 4137 / 4126 | 4126 |
| RTY | E3 | 4121/4126 | 4126 / 4137 / 4126 | 4126 |
| RTY | E16 | 4121/4126 | 4126 / 4137 / 4126 | 4126 |
| RTY | G1 | 4089/4126 | 4090 / 4093 / 4126 | 4090 |
| RTY | G2 | 4073/4126 | 4074 / 4077 / 4126 | 4074 |
| RTY | G3 | 4097/4126 | 4098 / 4101 / 4126 | 4098 |
| RTY | G4 | 4095/4126 | 4099 / 4108 / 4126 | 4099 |
| RTY | G5 | 4122/4126 | 4123 / 4126 / 4126 | 4123 |
| RTY | G6 | 4122/4126 | 4123 / 4126 / 4126 | 4123 |

## Bar alignment, missing entry or exit stamps

| Reading | Primary 88m | NQ 30m | NQ 60m | Short 88m |
|---|---:|---:|---:|---:|
| regular | 64 | 17 | 19 | 18 |
| observed | 0 | 2 | 0 | 0 |
| observed+minute | 64 | 19 | 19 | 18 |
| A1 keep ordinary timestamps for irregular file interruptions | 0 | 0 | 0 | 0 |

## Excursion field scores

| Reading | Primary 88m | NQ 30m | NQ 60m | Short 88m |
|---|---:|---:|---:|---:|
| M1 | 5283/5283 | 13037/13037 | 7598/7598 | 1428/1428 |
| M2 | 5234/5283 | 12919/13037 | 7556/7598 | 1425/1428 |
| M3 | 3014/5283 | 5852/13037 | 3886/7598 | 968/1428 |
| M4 | 60/5283 | 191/13037 | 57/7598 | 3/1428 |

Per-run free simulation, including net P&L for every first-pass pairing, is in replay.txt. Follow-up scoring is in followup.txt and cross_instruments.txt.
