# FastFunded50K_MFFU v3

**For MFFU Rapid EOD $50K Sim-Funded only.** Use MNQ one-minute bars. The strategy cannot identify the account program from a NinjaTrader account name.

`impl_mffu_funded_v1/FastFunded50K_MFFU.cs` SHA-256
`8df0641a48c8bf18d94925cc79533b122af7b2eef608119a9e40cc5302798a4b`

The directory keeps its v1 name so existing scripts still work. The last v1 source was `174a85bdb4ca1baaf0d39c509c19355ac7973f1b94b31273bf7811ab2c84a979`.

## 2026-12-23 · v3 live account evidence and missing bars

- **SPD-072.** The 26 account reads retry up to three times in 5 ms waits, starting each retry within a 15 ms monotonic budget. A late acquisition keeps the lock. Entry, cancellation and FPX paths recheck their dispatch windows after waits. If a final read waits, cancellation and FPX checks refresh the quote, bracket protection and account evidence once. A second wait defers dispatch to the next tick. Ledger acquisition and the emergency HOLD attempt stay zero-wait. An exhausted evidence read produces one `EvidenceContention` HOLD, including at startup. The optional drill order scan still skips a busy collection.
- **SPD-074.** A single structured `signal_blocked` observation reports the first missing VORB minute per session and each affected VBreak2 bucket close in Chicago time. Minute zero denotes an invalid VBreak2 session start. The wire format requires a side, so `LONG` is a placeholder for these directionless events. Current-session gaps found during historical preload publish at live startup. A failed telemetry write cannot trigger a HOLD.
- The strategy name, sizing, stops, targets, account record format 9 and Fleet protocol are unchanged.

The offline callback suite passed 187 groups and 4,380 checks. The shared `impl_v47/tests/run_tests.sh` runner compares v2 from `backup_before_v49_1223` with v3 on 18 synthetic one-minute scenarios using the NT8 stub. All 25 round trips matched, including sides, bracket values, quantities and orders. The runner also exercises 36 live and preload cases, a failed log write, 125 forced holds, all three dispatch deadlines and 100 cash-versus-fill races per CPU configuration.

## 2026-12-22 · v2 combined-net cache-only evidence check (SPD-021)

Hardened `OnTrail` and `NetEndsTrail` (from `3eb55a3bd1d8838421539edce3ed6af059f62f615a9f9d778ece27759f55aa6a`) so an unexplained cache-only `observedCash` balance cannot bypass fail-closed rejection on a single combined final net update. 187 groups and 4,376 checks passed with zero failures (`R176` delta-reviewed).

| File | SHA-256 |
| --- | --- |
| `FastFunded50K_MFFU.cs` | `1d3555ee8e666d44703b1ae9f1ff2b6e88f4fafa75ca8d465d6c45f75af8d3aa` |

## 2026-12-22 · v2 multi-fill cash settlement

The same fix as in [FastEval50K v48](../impl_v47/CHANGES.md), which describes the live fault, the ordered cash trail and what still latches HOLD. This round shares the v2 label. The previous round's source was `19e284c994601f8db9fc6a19f6a5b53385a6b28b2f7b95edb701d46fa550930a`.

The cash tracking here differs from the standard builds, so three points are specific to MFFU:

- A second gross posting for the same close set `Broken`, which vetoed both FPX and settlement. A complete proof now overrides it. Otherwise it still vetoes.
- In a multi-fill trade the components of an entry fee must complete within 5 ms, as in the standard builds. A single closing fill still accepts entry components at any pace.
- FPX can still go out before the cash of a completed partial close arrives. The standard builds wait for it. This round changes neither.

187 groups and 4,355 checks passed with zero failures, including the 14 shared groups in `impl_v47/tests/CashTrailTests.cs`. The standalone build and the joint build with FastEval50K v48 and FastFunded50K v9 passed Roslyn `-langversion:7.3 -warnaserror+`.

| File | SHA-256 |
| --- | --- |
| `FastFunded50K_MFFU.cs` | `3eb55a3bd1d8838421539edce3ed6af059f62f615a9f9d778ece27759f55aa6a` |

## 2026-12-22 · v2 execution latency

Both rounds are the same as in [FastEval50K v48](../impl_v47/CHANGES.md), which describes the startup compilation, the retained clean record, both timing lines and the log-failure behavior. The first round's source was `218de88df97ed303692ba072eebc1bbcbf6a29ccd09210a4e511aca6abd6aa34`. `TelSubmit` already recorded UTC right before the order call and is unchanged. The news blackout deadline and its checks are unchanged. Tier-1 news exits also dispatch before their log lines.

173 groups and 3,678 checks passed with zero failures. The standalone build and the joint build with FastEval50K v48 and FastFunded50K v9 passed Roslyn `-langversion:7.3 -warnaserror+`. The Fleet replay accepts both timing lines. In the offline stub the first entry of a process reaches the order call in 9.2 ms instead of 155.7 ms, and the first scheduled exit in 1.0 ms instead of 16.1 ms. Hashes are in [SHA256SUMS](tests/SHA256SUMS).

| File | SHA-256 |
| --- | --- |
| `FastFunded50K_MFFU.cs` | `19e284c994601f8db9fc6a19f6a5b53385a6b28b2f7b95edb701d46fa550930a` |

## 2026-12-20 · R171 telemetry corrections

- **B3** When Stage 2 has no verified round-turn rate and no positive finite execution fees, `trade_complete` reports `actualFeeUSD=-1`, `netActualUSD=null` and `driftUSD=null`. Modeled fees and net remain numeric. The calibration HOLD is unchanged.
- **B4** Until the first session line of each run, persisted telemetry uses `no entry: CT session awaiting validation, TELEMETRY_V1 `. This includes the prior session’s `session_eod` after delayed cash arrives. Later telemetry keeps the `waiting: ` prefix.
- **B6** A platform `SessionClose` without a dispatch quote keeps the average fill price and reports `expectedExitPrice=null` and `exitSlipTicks=null`. A weighted benchmark requires a captured price for every exit fill.

The offline NT8 suite passed 105/105 groups and 1,538 checks with zero failures. The standalone build and both four-strategy builds pairing the MFFU strategies with v46/ff7 and v47/ff8 passed Roslyn `-langversion:7.3 -warnaserror+` with zero errors and zero warnings.

`run_tests.sh` also runs the shared Python replay check against the unmodified Fleet CLI. Ordinary startup and the Friday-to-Monday restart with delayed cash both returned `issues=[]`. Changing only the early `session_eod` prefix back to `waiting: ` reproduced `INCOMPLETE`.

| File | SHA-256 |
| --- | --- |
| `FastFunded50K_MFFU.cs` | `a341404d9bee22f6c3cb2a248e668c5485752b73262a6832bebee192888bf155` |
| `tests/MffuFundedTests.cs` | `bfdc280c5a30ecb8c103c79e181c9ba3ca6671b9aefbefc8d4628177c35a9cc9` |
| `tests/run_tests.sh` | `f7dc1daf0b7d2c143f1e37f85b6ea194da9bc051a642810db6dd2f6538758847` |
| `../impl_mffu_eval_v1/tests/check_fleet.py` | `c485947529ab0d4edb6a8eb8f5772e1e5571faf8562906434b9baaded25c67de` |

## 2026-12-20 · Live TELEMETRY_V1

- Each booked trade with fills records entry execution count, first-to-last fill span, fill-weighted prices, hold time and fees. Positive slippage means adverse fills. Managed exits use the stop or limit price, and FPX uses the checked bid or ask. Excursions use primary bar highs and lows while exposed plus execution prices. Cash-only trades use the verified round-turn fee.
- Blocked and capped signals count once per trading date, slot, bar and reason. Funded records Tier-1 entry blackouts at signal and dispatch time. A news exit adds one `NEWS_FLATTEN` safety event and classifies the resulting FPX as `NewsFlatten`, including overdue news deadlines.
- Rollover records the completed session before updating the floor. Drift is confirmed minus modeled profit. Room uses the lower balance. The opening range width and counters are observations from the running instance. Format 9 is unchanged.
- Safety events use fixed labels. No account values identifying the user, paths or free-form fault messages enter JSON. Telemetry failures never latch HOLD. The startup banners and mandatory log failure handling are unchanged.
- The printed message starts with `TELEMETRY_V1 ` after the timestamp. Fleet rejects an unrecognized bare prefix, so the persisted log uses `waiting: ` before the marker, or `signal skipped, ` for a blocked signal during initial cash reconciliation. Read JSON after the marker. The trade payload omits `alias` as specified. The separate `impl_telemetry/schema.py` reader currently requires that field on trades and rejects them without it.

The offline suite passed 102/102 groups and 1,517 checks with zero failures. Standalone and four-strategy Roslyn builds with v46/ff7 and v47/ff8 passed under `-langversion:7.3 -warnaserror+` with zero warnings or errors. All 480 synthetic Analyzer comparisons matched the prior source across 460 round trips and 10 byte-identical CSVs, with no telemetry. Unmodified Fleet replay returned no issues on ordinary and delayed-cash startup logs and on execution-fee and cash-only trade fixtures with all four event types.

| File | SHA-256 |
| --- | --- |
| `FastFunded50K_MFFU.cs` | `921b915506e5d59724b1c6c4670354eb27422f19e033603223866c108341fdc1` |
| `tests/MffuFundedTests.cs` | `2b4c177a1afb621e7f4aa46c79b2c6d8fb630736b5828783533ee9ee96441262` |

## 2026-12-20 · R170 cash reconciliation

- **B1.2** A partial exit can post its commission before gross profit. Debits must decrease monotonically and stay within the fee for the newly closed quantity. The two-micro test follows $50,000.00 → $49,998.10 → $49,997.15 → $50,037.15 and sends FPX for one micro.
- **B1.3** Once a settled exit matches its calculated net, the strategy retains the exact net and observed fee debits for later exits and final reconciliation. The FPX fill adds $10 gross, confirms $50,046.20 and clears the recovery marker. Tests also cover three micros, excess debits and reversals to previously matched balances.
- **B1.4** A stale `Account.Get` read of $49,998.10 after cash events of $49,996.20 and $50,016.20 leaves the closing fee history intact. Dispatch and confirmation still require agreement with the latest event. An unfamiliar cache value remains evidence.

The offline NT8 suite passed all 93 groups and 1,426 checks. The standalone build and four-strategy builds pairing both MFFU strategies with v47/ff8 and v46/ff7 passed with zero errors and zero warnings under Roslyn `-langversion:7.3 -warnaserror+`.

| File | SHA-256 |
| --- | --- |
| `FastFunded50K_MFFU.cs` | `70c302e7afaf9bf84d556c436b46d88ecb784b94ef5b0bb549b1eb8534c5c435` |
| `tests/MffuFundedTests.cs` | `9a38a530dfd54d1bb4575a9fb2fdab631154dbb0c1deb03ce4bce64cc57c551d` |

## 2026-12-20 · Audit Lens 4

- **B1** Verified entry fees can post in components across partial fills, including before execution callbacks. The pending order quantity bounds the debit until settlement. A partial cancellation immediately reduces that bound. A lagging cash cache can delay dispatch without triggering a false reversal.
- Before the 11:15, 14:30 and 15:05 CT exits or the 12:55 CT Tier-1 flatten, confirmed fills must cover the observed debit. Execution-reported fees cap that debit. Cash-only fees must match the configured entry amount within half a cent. Credits, reversals and excess debits still veto dispatch. Reconciliation accepts intermediate entry balances.
- **B5** Live stop-room checks reserve the higher of modeled cost and verified round-turn fees. Analyzer sizing, targets and modeled P&L retain `CostPerMicro`.
- **B2** After 60 seconds, a flat calibration trade with matching exposure and settled orders logs one informational note. The original HOLD and recovery marker remain until manual reconciliation. Unresolved exposure or orders still trigger the cleanup fault.

The offline suite passed all 87 groups and 1,326 checks. It covers two and five fills spaced 20, 200 and 1,500 ms apart, single and four-component fees, pre-fill debits, 30 micros, partial closes and cancellations, cash vetoes, $2.90 sizing and clean versus dirty calibration at 65 seconds.

The standalone and four-strategy joint builds used Roslyn `-langversion:7.3 -warnaserror+` and the offline NT8 stub. Both passed with zero errors and zero warnings.

## Changes from FastFunded50K v7

- Dedicated class, namespace `NinjaTrader.NinjaScript.Strategies.FastFundedMffu`, chart tag, build banners and `Documents\NinjaTrader 8\FastFunded50K_MFFU` folder. Preset 21 is fixed. Both live and Analyzer paths are separate from sibling strategies.
- The default and live maximum are 30 micros. VORB and VBreak2 use 30% and 20% of the range yardstick. S6 stays off. Risk remains 7.5% of available room until the $2,000 EOD trailing floor locks at +$100, then 10%. The target multiplier stays at 2, subject to native limits. Forcing one micro requires stop risk at or below 20% of room.
- Removed the $300 daily entry cap, 40% consistency test and $2,000/$2,500 payout ceilings. Both daily caps are zero. The Analyzer requests the full amount above the $2,100 buffer and $1,500 strategic reserve once it reaches $500. The first request is possible at +$4,100. Later requests also require $500 net growth from the previous post-payout balance. CSV amounts are gross. Realtime gives reminders only. [MFFU Rapid EOD rules](https://help.myfundedfutures.com/en/articles/16158363-rapid-eod-50k-a-comprehensive-look)
- Preserved v7 reconciliation, cash and order checks, Stage 2 bounded unverified entry debits, heartbeat, watchdog and shortened-session guard. SafetyFlat remains 15:05 CT, five minutes ahead of the [regular cutoff](https://help.myfundedfutures.com/en/articles/9558251-permitted-times-to-trade). Check holiday hours separately.

**Fleet compatibility & Stage-1 deployment note.** The 17 format-9 keys and order are unchanged, with `FundedVersion=21`. `impl_fleet/` natively supports Preset 21 (`FastFunded50K_MFFU`), the 4-line `MFFU Tier-1 news:` startup banner, `MFFU:` payout reminders, and uncapped daily profit. Before enabling `FastFunded50K_MFFU` live, Stage 1 observation must confirm how MFFU's Tradovate adapter reports `CashValue` on a Rapid EOD Sim-Funded account (`$50,000` nominal vs `$0` starting balance, since live validation currently expects positive starting cash). Also note: if NinjaTrader restarts unexpectedly with an unverified live position on a Tier-1 news day before `12:55 CT`, the strategy intentionally stays in `HOLD` (`recoveryRequired=1`) and never auto-adopts/auto-closes unknown exposure — the owner must verify and flatten manually via Tradovate Web before `12:58 CT`.

## Tier-1 protection

[MFFU’s news policy](https://help.myfundedfutures.com/en/articles/8230009-news-trading-policy) requires an empty position and order book through the two-minute window on either side of the release. Realtime requires `EnforceTier1NewsBlackout=true` and `NewsBlackoutPadMinutes` from 3 through 30. The default is 5. Chicago local times follow daylight saving time.

| Release CT | Entry block, inclusive | Flatten by strategy request | Restricted interval CT |
| --- | --- | --- | --- |
| 07:30 | 07:24–07:35 | 07:25 | 07:28–07:32 |
| 13:00 | 12:54–13:05 | 12:55 | 12:58–13:02 |

The entry block starts one bar early. Historical bars request FPX. Realtime checks bar and dispatch times and shortens the scheduled exit to the earliest applicable deadline. The five-second watchdog acts on its first eligible audit at or after the deadline. It cancels a pending entry remainder before closing confirmed fills with `FPX1_<entry signal>`. NinjaTrader cancels [managed stops](https://static.ninjatrader.com/support/helpGuides/nt8/setstoploss.htm) and [targets](https://ninjatrader.com/support/helpGuides/nt8/setprofittarget.htm) when the position closes. Verify flatness and cancellation acknowledgments before the restricted interval. A stalled dispatcher, broker delay, disconnect or v7 safety veto can prevent timely completion.

A restart with an unresolved trade stays on HOLD. Format 9 lacks the original entry time, slot and order ownership evidence. The logged safety/news deadline is an upper bound for manual recovery. The strategy never adopts that trade.

## Built-in calendar

The supplied schedule has **56 distinct timestamps**. Both listings for November 17, 2027 share one guard. BLS coverage starts in December 2026. Earlier historical runs need supplemental dates. The [Fed calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm) and [revised 2027 schedule](https://www.federalreserve.gov/newsevents/pressreleases/monetary20261112a.htm) identify October 26–27 as a strategy meeting without the usual decision. Future dates and projected minutes can change. Check the [CPI](https://www.bls.gov/schedule/news_release/cpi.htm) and [Employment Situation](https://www.bls.gov/schedule/news_release/empsit.htm) schedules for revisions.

| Event | CT | Dates |
| --- | --- | --- |
| FOMC statements | 13:00 | 2026-01-28, 2026-03-18, 2026-04-29, 2026-06-17, 2026-07-29, 2026-09-16, 2026-10-28, 2026-12-09 |
| FOMC statements | 13:00 | 2027-01-27, 2027-03-17, 2027-04-28, 2027-06-09, 2027-07-28, 2027-09-15, 2027-11-17 |
| FOMC minutes | 13:00 | 2026-02-18, 2026-04-08, 2026-05-20, 2026-07-08, 2026-08-19, 2026-10-07, 2026-11-18, 2026-12-30 |
| FOMC minutes | 13:00 | 2027-02-17, 2027-04-07, 2027-05-19, 2027-06-30, 2027-08-18, 2027-10-06, 2027-11-17, 2027-12-08 |
| CPI | 07:30 | 2026-12-10 |
| CPI | 07:30 | 2027-01-13, 2027-02-11, 2027-03-10, 2027-04-13, 2027-05-12, 2027-06-10, 2027-07-14, 2027-08-11, 2027-09-14, 2027-10-14, 2027-11-10, 2027-12-10 |
| NFP | 07:30 | 2026-12-04 |
| NFP | 07:30 | 2027-01-08, 2027-02-05, 2027-03-05, 2027-04-02, 2027-05-07, 2027-06-04, 2027-07-02, 2027-08-06, 2027-09-03, 2027-10-08, 2027-11-05, 2027-12-03 |

`ExtraNewsBlackouts` defaults to empty. Append Chicago releases in the exact form `2028-01-26@13:00;2028-02-16@13:00`. An empty token or malformed date fails closed. Load all required dates before extending `NewsScheduleValidThrough` (default `2027-12-31`, inclusive). The live startup, rollover and watchdog checks enforce this horizon. Changing the date alone adds no events.

## Verification

The local `optimize_mffu_rapid_eod.py` sweep used 252-session MNQ windows, 30 micros, $2.90 round-trip costs, $2 modeled costs and a 90% trader share. Mean kept cash per window follows. IS covers 781 starts from 2019-11-25 to 2022-11-30. OOS covers 509 starts from 2024-01-02 to 2025-12-18.

| Daily cap | Reserve | IS kept | OOS kept | Largest OOS day |
| --- | --- | ---: | ---: | ---: |
| $300 | $2,000 | $5,918 | $4,524 | $987 |
| None | $2,000 | $6,735 | $5,357 | $2,409 |
| $300 | $1,500 | $5,710 | $4,390 | $983 |
| None | $1,500 | $6,910 | $4,392 | $1,887 |

Removing the cap at **$2,000 reserve** reproduced **+13.8% IS / +18.4% OOS**. With the requested **$1,500 reserve**, the uncapped row was **+16.8% IS / −2.9% OOS** versus the first row. The optimizer uses a 12:54 exit decision. Repeating with the specified 12:55 decision and entry-bar filter gave $6,947 IS and $4,344 OOS for preset 21. These are simulations. The observed one-day maximum below $2,500 does not guarantee staying below the [automatic Live transition threshold](https://help.myfundedfutures.com/en/articles/13134718-understanding-rapid-live).

A separate C# diagnostic replay with the v7 driver, MNQ one-minute history through 2026-12-08 and the optimizer’s pre-2026 FOMC dates in `ExtraNewsBlackouts` eliminated **48 prohibited FOMC holds**. Trade intervals overlapping 12:58–13:02 CT fell from 48 of 4,617 trades with enforcement off to 0 of 4,624 with enforcement on. Each run processed 2,670,437 bars over 1,965 sessions. Both used the reference flat-rollover exceptions for 2020-09-10, 2020-09-11, 2020-10-23 and 2025-08-29.

Run `bash tests/standalone.sh` and `bash tests/run_tests.sh` with the local .NET 8 SDK. Both use offline stubs and C# 7.3 with warnings as errors. The separate joint compilation with FastEval50K, FastFunded50K and FastEval50K_MFFU passed. No connected-platform testing or deployment was performed.
