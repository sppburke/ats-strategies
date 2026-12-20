# FastEval50K_MFFU v1

For the [MFFU Rapid EOD $50K evaluation](https://help.myfundedfutures.com/en/articles/16158363-rapid-eod-50k-a-comprehensive-look) only. The plan has a $3,000 target, $2,000 end-of-day trailing loss limit, four trading days minimum, 30% consistency and a three-mini or 30-micro limit. SafetyFlat remains 15:05 CT, five minutes before the [15:10 CT cutoff](https://help.myfundedfutures.com/en/articles/9735811-futures-instrument-list).

## Changes from FastEval50K v46

- The strategy uses the `FastEvalMffu` namespace, `FastEval50K_MFFU` class, separate chart label, build banners and its own NinjaTrader data folder. Startup rejects funded mode, invalid MFFU settings and sizes outside 1–30 micros.
- `ProfitTarget` rises from $3,000 to $3,035 for a $35 cushion. `MaxMicros` falls from 40 to 30. The $300 replacement threshold, daytime VORB and VBreak2 defaults, shortened-session guard, reconciliation, Stage-2 exit checks, watchdog and heartbeat remain from v46.
- `EvalRiskFrac=0.25` sizes from the tick-rounded, native-capped stop. A one-micro fallback requires risk within 35% of room. Sizing reserves costs and $60 of room.
- `DailyTargetCap=875` leaves $25 below 30% of $3,000. Live startup restricts `DailyTargetCap` to `$150–$890` (so `3 × DailyTargetCap <= $2,670 < $3,000`, mathematically preventing `<4`-day or `>30%` consistency passes on normal fills; `0` remains allowed in Analyzer mode for baseline sweeps). When the daily goal is tighter, size scales down and entries stop below $150 remaining. `DailyEntryStop=650` locks out new entries at $650 daily net. Live daily limits compare `max(modeledDayPnl, confirmedDayPnl)` so cheaper live commissions (`$1.90/RT` vs `$2.00` modeled) never allow an extra entry past `$650` or overshoot `$875`. Tick rounding and fills can still nudge realized profit slightly above `DailyTargetCap`.
- `MaxEntriesPerSlot=1` allows one submission per daytime signal per Chicago trading day. Restart deduplicates the slot and date tagged signals in orders, execution links and logged entry returns. Zero disables each daily or slot limit. NinjaTrader stores the four properties in strategy settings. Startup validates and logs them. Fleet's 17-key format-9 record is unchanged.
- Analyzer passes require $3,000, four traded days and a best net day at most 30% of total profit. Live `PASSED` still stops entries at $3,000 confirmed profit. Verify days and consistency on the MFFU dashboard before treating the evaluation as complete.

## Reproduced historical results

| Optimizer configuration | IS pass | OOS pass | OOS cost per pass | Median days to pass OOS |
| --- | ---: | ---: | ---: | ---: |
| MFFU defaults | 277/498 (55.6%) | 217/351 (61.8%) | $267 | 19 |
| v46 baseline | 40/498 (8.0%) | 34/351 (9.7%) | $1,703 | 7 |

The local MNQ optimizer sampled alternate starts in 2019–2023 and 2024–2026 with up to 120 sessions, a $165 fee per attempt, $2 modeled cost and $2.90 realized cost per micro. **0.0% of OOS days exceeded $900** with the MFFU settings. The baseline models v46 under MFFU constraints. These are historical simulations.

A separate offline C# chain replay covered 2,670,437 bars and 2,666 trades. It recorded 43 qualifying passes, a maximum of 30 micros and no account-day over $900. Run `bash tests/standalone.sh` and `bash tests/run_tests.sh` for the standalone build and regression suite. Both use the local NT8 stub and Roslyn C# 7.3 with warnings as errors.
