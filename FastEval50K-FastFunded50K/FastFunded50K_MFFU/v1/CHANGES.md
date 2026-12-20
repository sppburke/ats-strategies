# FastFunded50K_MFFU v1

**For MFFU Rapid EOD $50K Sim-Funded only.** Use MNQ one-minute bars. The strategy cannot identify the account program from a NinjaTrader account name.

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
