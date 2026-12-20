# VERDICT: BLOCKED

Four blocking findings in the MFFU-specific behavior. Both frozen originals are intact.

## Blocking

1. **Funded restart does not enforce the news deadline.**  
   `FastFunded50K_MFFU.cs:5006–5023, 5043–5044, 7216`

   Restarting at 12:45 CT with an unresolved position before a 13:00 FOMC release calculates the 12:55 deadline, logs it, enters HOLD and returns before starting the watchdog. Existing exposure and working brackets can survive into MFFU’s [prohibited window](https://help.myfundedfutures.com/en/articles/8230009-news-trading-policy).

   **Fix:** Require an independently supervised recovery mechanism that verifies ownership, closes confirmed exposure and verifies order cancellation. Preserve HOLD when ownership cannot be established and escalate immediately for manual intervention.

2. **Funded order cleanup starts at the requested deadline.**  
   `FastFunded50K_MFFU.cs:2363–2374, 2386–2387, 7130–7135, 7155–7158, 7193–7200`

   At 12:55 CT with the default five-minute pad, cancellation and flattening only begin. Managed brackets remain working until the exit fills. This misses the requested pre-pad clearance requirement, although normal execution still has three minutes before MFFU’s actual restriction.

   **Fix:** Start cancellation and flattening earlier, for example at 12:54, and verify flat exposure and terminal order acknowledgments by 12:55.

3. **Eval can enter again after reaching $650 realized daily profit.**  
   `FastEval50K_MFFU.cs:2833–2837, 2871–2881, 5427–5430, 5477–5478`

   Reproduced with 11 MNQ micros gaining 122 ticks. At MFFU’s [published $1.90 round-trip cost](https://help.myfundedfutures.com/en/articles/9735811-futures-instrument-list), actual net is $650.10. The strategy records $649 using its $2 modeled cost and permits another three-micro entry.

   **Fix:** Apply live daily limits using confirmed daily net. The existing format-9 fields support calculating `confirmedProfit - (xi - dayPnl)` without changing the record schema.

4. **Live eval can permanently declare an inconsistent account PASSED.**  
   `FastEval50K_MFFU.cs:4553–4566, 4944–4955, 5587–5597, 5643–5661`

   Reproduced with the accepted `DailyTargetCap=950` setting. Four days totaling $3,039 with a $951 best day produce 31.29% consistency. Analyzer correctly refuses the pass. Live `NextStatus` returns `PASSED` and permanently disables entries. The [Rapid EOD rules](https://help.myfundedfutures.com/en/articles/16158363-rapid-eod-50k-a-comprehensive-look) require 30%.

   **Fix:** Reconstruct confirmed trading days and best daily net across restarts. Require all three qualification conditions before declaring PASSED. Use a reconciliation hold when historical evidence is incomplete. Update Fleet’s corresponding status expectation.

## Non-Blocking / Informational

- **Isolation passes.** All four strategies compiled together in memory under Roslyn C# 7.3 against the offline NT8 stub. Class names, namespaces, default folders, banners and chart identifiers are distinct.
- **Startup guards pass.** Tested the specified invalid settings, malformed calendar entries and exact 17:00 CT expiry rollover.
- **Calendar passes with qualifications.** All 57 listed events resolve to 56 distinct timestamps. Dates and Chicago conversions match the [Fed calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm), [revised 2027 schedule](https://www.federalreserve.gov/newsevents/pressreleases/monetary20261112a.htm), [CPI](https://www.bls.gov/schedule/news_release/cpi.htm) and [NFP](https://www.bls.gov/schedule/news_release/empsit.htm) schedules. Future minutes remain projections. January–November 2026 CPI/NFP coverage is absent, affecting historical replay.
- **Eval sizing and slot restoration pass.** No invalid targets across 7,392 sizing cases. Partial fills deduplicated correctly, and cancelled submissions consumed their slot.
- **Preset 21 and format 9 pass.** Verified the specified funded parameters and forced-micro boundary. Fleet readers changed concurrently during review. Their current versions accept preset 21, and Python parsing passed idle and recovery records.
- **Deployment uncertainty.** MFFU publishes a $0 funded starting balance. Confirm the actual NT8 adapter's `CashValue` representation because funded validation requires positive cash (`FastFunded50K_MFFU.cs:5483–5485`).

## Frozen-file verification

| Original | SHA-256 | Result |
|---|---|---|
| `impl_v46/FastEval50K.cs` | `5b1eeadf99b771da44828f0d9e945f31c9588bd2c77bdc9becd233f556282a6c` | Exact match |
| `impl_ff7/FastFunded50K.cs` | `86acbce5f91cd02e378b7a3e63e9a51ae24f9e2ebe20a55caaa89fec76f1f4ff` | Exact match |

Both full unified diffs reviewed. No files modified. Verification used offline NT8 stubs and in-memory probes. Connected-platform execution remains unverified.