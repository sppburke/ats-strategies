# Strategy 3 Enhanced replication findings

> **Native results (2026-11-24).** This is the research record as the research pass wrote it, before the NinjaTrader runs. The class was then compiled and run natively: see *Native verification* in [Strategy3EnhancedIndep.md](../../Strategy3EnhancedIndep.md). Where the text below calls native runs pending, or gives a verdict, it predates those results.

The independent Python replay reproduces all **5,283** locally scored trades from the primary NQ 88-minute oracle. It also produces **byte-identical simulated exports** for the entire 30-minute, 60-minute and shorter 88-minute NQ runs. These are independent Python results. NinjaTrader 8.1.7.2 still needs to compile the delivered class and produce its own exports. The full 2019–2026 primary window and the full set of fit contracts remain partial.

## Oracle census

Primary run is NQ DEC26, Minute 88, instrument trading hours, 2019-01-01 to 2026-11-13. The headerless export has 10,533 trades, including trade 0 on 2019-01-03 at 07:40. It earns $144,225 before costs. All entries carry quantity one. They use `L` for 4,885 longs and `S` for 5,648 shorts. For nonzero realized trades the contract contributes $20 per point. There are 2–9 trades on a typical date, with a mode of five (729 dates), two dates with one, and one date with nine.

| Exit name | Count | Observed behavior |
|---|---:|---|
| Stop loss | 6,631 | All −$200, corresponding to 40 ticks |
| Profit target | 3,630 | All +$400, corresponding to 80 ticks |
| Exit on session close | 205 | 182 at 16:00, 18 at 12:00 and five at 12:15 |
| Close position | 67 | Every one shares its timestamp with an opposite entry |

A total of 10,076 positions exit on their entry bar. The most common same-session re-entry follows a stop by one bar (3,773 instances) or a target by one bar (2,280). The longest trade in the primary export lasts 500 minutes. Regular 88-minute fills have these stamps.

| Fill clock (Central) | Long | Short |
|---|---:|---:|
| 04:44 | 1,045 | 0 |
| 06:12 | 0 | 969 |
| 07:40 | 0 | 881 |
| 09:08 | 0 | 924 |
| 10:36 | 1,010 | 998 |
| 12:04 | 976 | 959 |
| 13:32 | 921 | 0 |
| 15:00 | 908 | 0 |
| 16:00 | 0 | 893 |

Early closes add three shorts at 08:15, 17 longs and 21 shorts at 12:00, and eight longs at 12:15. Every primary entry falls Monday–Friday. The census output (`replica/Strategy3Enhanced/analysis/characterize.txt`, regenerable, not committed) also records hourly/weekday counts, holding times, exit mixes and re-entry histograms for all four NQ runs.

The fit directories’ top-level run summaries repeat the primary count in the task list. The actual trade exports differ by instrument. The generic fit and explicit NQ fit are byte-identical to the primary. The remaining fit exports contain 4,228 6B, 5,157 6E, 4,295 6J, 6,652 CL, 6,084 ES, 7,360 GC, 4,842 HG, 5,868 NG, 9,179 RTY, 3,619 SI, 9,520 YM, 3,588 ZB, 3,637 ZC, 3,686 ZN, 3,899 ZS and 3,914 ZW trades. The 22 box recipes use the applied dates, chart interval and actual futures contract, including ZS JAN27. Safe Analyzer settings and contract census (`replica/Strategy3Enhanced/analysis/characterize.txt`, regenerable, not committed)

## What was pinned

- **Bar clock and data alignment.** The 88-minute bars align to 17:00 Central. A 03:16 close submits for the 04:44 bar and a 15:00 close submits for the 16:00 bar. The 30- and 60-minute runs distinguish the window endpoints. For example, the 30-minute 04:00 fills are all long, 04:30 fills are all short, and 09:00 first permits either side. The signals are on the preceding bar. Early-close truncation follows the observed aligned endpoint. April 5, 2023 stopped providing minute bars at 13:03. Retaining the ordinary 13:30 bar stamp restores the keyed 30-minute trade and price.
- **Direction and state.** The open PFE(14, 10) slope and the published time matrix explain the direction. Flat PFE takes the short branch from the open source. Managed reversals are required. Dropping the loss limit or requiring a strict breach lowers the primary conditional score from 5,279 to 5,236 before testing the reversal-order reading. The primary never reaches 20 trades in a day. The 30-minute oracle does, on 96 dates.
- **Fill-relative exits.** The X2 model predicts all 5,283 primary entries at the bar open and all 5,283 exits at the correct price, bar and order name. All 5,223 bracket prices agree with the fill-relative tick rule. A signal-close base yields 1,128 exact prices among those bracket exits. When both orders are reachable, the virtual bar travels first toward the nearer extreme, with the high first on a tie. Stops accept a touch and profit limits require penetration. The X2 model uses open-price gap fills. The tests establish the coexistence of immediate bracket fills, market reversals at the open, and session market exits at the last close.
- **Excursions.** Include entry and exit prices, full OHLC ranges for bars held through their close, and the full final bar for a session-close exit. For stops, targets and reversals on the exit bar, use the exit price without adding that bar’s high and low. This matches both MAE and MFE for all primary-window rows. Excursion checks and hashes (`replica/Strategy3Enhanced/analysis/excursions.txt`, regenerable, not committed)
- **Win pause.** All four NQ runs contain entries after sequences of three profitable closes on the same date. The ordinary all-trade pause and the tested historical trade visibility variants do not improve cross-run agreement. E3 and E16 happen to match the 88-minute baseline but miss 70 and 78 additional conditional entries on 30-minute bars. The historical mode therefore leaves this gate inactive. In live mode the class implements three consecutive positive trades and a daily reset, an interpretation that still needs independent live validation.

## Reversal order collision

With E1 and X2, every recorded primary trade matches, but the model adds 16 entries on four dates. The 30-minute run has the same pattern with 19 extras on four dates. Each affected cluster starts after a reversal in which the new trade stops on the entry bar and that bar also reaches the predecessor’s profit target. This gives a reproducible OHLC condition to test without introducing another numerical threshold. For example, on 2023-11-08 the long reverses to short at 06:12 on the 88-minute run and the new short immediately stops. E1 expects another short at 07:40. The oracle next trades a long at 15:00. See residual ledger (`replica/Strategy3Enhanced/analysis/residuals.txt`, regenerable, not committed) and reversal bar diagnostics (`replica/Strategy3Enhanced/analysis/reversals.txt`, regenerable, not committed).

G6 treats the eligible direction at the collision bar’s close as suppressed through the next eligible opposite submission or date reset. It reproduces NQ across all tested intervals, while G5 leaves three extra 30-minute trades. The condition refers to the old target being reachable under the same NT8 bar, even though the recorded old trade itself exits at the reversal. This is an observational order rule. The available evidence cannot establish whether the keyed strategy or a native queued-order interaction causes the original effect. The delivered class implements G6 during historical processing and uses managed order methods throughout. The box should verify when NT8 exposes both closed trade records to the strategy.

## Independent replay results

Conditional counts use the 300-bar warm-up on runs with earlier local history and the first eligible bar on the short 88-minute run. The free-running counts below use the full audited windows where the local file covers independent startup. The primary subset starts on 2023-01-09 at 13:32 Central and ends on 2026-11-13 at 16:00.

| NQ oracle | Conditional entries | Conditional exits | Identical free-running trades | Entry recall / precision | Net simulated / oracle |
|---|---:|---:|---:|---:|---:|
| Primary 88m, scored local window | 5,283/5,283 | 5,283/5,283 | 5,283/5,283 | 100% / 100% | $90,580 / $90,580 |
| 30m, full audited window | 13,037/13,037 | 13,037/13,037 | 13,134/13,134 | 100% / 100% | $13,075 / $13,075 |
| 60m, full audited window | 7,598/7,598 | 7,598/7,598 | 7,699/7,699 | 100% / 100% | $76,485 / $76,485 |
| Short 88m, full audited window | 1,427/1,427 | 1,428/1,428 | 1,428/1,428 | 100% / 100% | $34,225 / $34,225 |

The last three results reproduce the complete trade files from local market data and the documented configuration, with SHA-256 `056196c8…be718`, `d6083f7a…b65` and `9e0b0c08…e0`, respectively. The primary subset is byte-identical after offsetting the independently generated row indices by the 5,250 pre-cutoff rows. The subset hash is `ba47d59d…7a991`. Pre-cutoff rows supply the serialization index offset only. Independent CSV hashes (`replica/Strategy3Enhanced/analysis/excursions.txt`, regenerable, not committed)

The same rules were applied to the other available fit-contract data without changing strategy settings. Their `identical` counts use the execution fields (entry and exit stamp, side, price, exit name and P&L), with USD P&L read to cents. The cross-contract scripts also identify the exact dates of extra and missing entries. Cross-instrument scores and residuals (`replica/Strategy3Enhanced/analysis/cross_instruments.txt`, regenerable, not committed)

| Fit contract, 88m | Conditional entries | Conditional exits | Identical / oracle trades | Simulated | Net simulated / oracle |
|---|---:|---:|---:|---:|---:|
| ES | 3,099/3,105 | 3,105/3,105 | 3,101/3,105 | 3,106 | −$9,575 / −$10,687.50 |
| YM | 4,808/4,818 | 4,817/4,818 | 4,808/4,818 | 4,813 | −$35,055 / −$34,770 |
| RTY | 4,122/4,126 | 4,126/4,126 | 4,123/4,126 | 4,126 | −$40,475 / −$39,875 |

The ES and RTY price models match every conditioned trade. On 2025-09-25 at 07:40, the YM replay applies one tick of open-price improvement to a short target. The oracle uses the target level, 47,887. The remaining entry gaps show that the NQ-selected collision handling does not fully reproduce the other contracts. The 2019–2022 primary history and other fit-market price series are unavailable locally. The disabled optional filters have published descriptions but no full enabled-state rules or replay evidence. The visual settings retain their panel defaults and have no chart implementation.

## Readings and evidence

The candidates and their source rationale were written before each scoring pass in [analysis/Readings.md](analysis/Readings.md). `replay.py` gives conditional and free-running metrics for every first-pass reading. `followup.py` tests alignment and the reversal alternatives, `cross_instruments.py` scores cross-market portability, and `excursions.py` checks the complete NQ trade export fields and hashes. All scripts run on Python 3 standard library against data read in place.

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
