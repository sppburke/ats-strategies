# FastEval50K_MFFU v3

For the [MFFU Rapid EOD $50K evaluation](https://help.myfundedfutures.com/en/articles/16158363-rapid-eod-50k-a-comprehensive-look) only. The plan has a $3,000 target, $2,000 end-of-day trailing loss limit, four trading days minimum, 30% consistency and a three-mini or 30-micro limit. SafetyFlat remains 15:05 CT, five minutes before the [15:10 CT cutoff](https://help.myfundedfutures.com/en/articles/9735811-futures-instrument-list).

`impl_mffu_eval_v1/FastEval50K_MFFU.cs` SHA-256
`64aac0e38b115e1216d6d12c434cfcafecd69c13d01e20e425596183cd04ea38`

The directory keeps its v1 name so existing scripts still work. The last v1 source was `050e31461245456ee564d9ba5c0f1554678a4c7c8a8aaaa0a23ee75d03dde15b`.

## 2026-12-23 · v3 live account evidence and missing bars

- **SPD-072.** The 26 account reads retry up to three times in 5 ms waits, starting each retry within a 15 ms monotonic budget. A late acquisition keeps the lock. Entry, cancellation and FPX paths recheck their dispatch windows after waits. If a final read waits, cancellation and FPX checks refresh the quote, bracket protection and account evidence once. A second wait defers dispatch to the next tick. Ledger acquisition and the emergency HOLD attempt stay zero-wait. An exhausted evidence read produces one `EvidenceContention` HOLD, including at startup. The optional drill order scan still skips a busy collection.
- **SPD-074.** A single structured `signal_blocked` observation reports the first missing VORB minute per session and each affected VBreak2 bucket close in Chicago time. Minute zero denotes an invalid VBreak2 session start. The wire format requires a side, so `LONG` is a placeholder for these directionless events. Current-session gaps found during historical preload publish at live startup. A failed telemetry write cannot trigger a HOLD.
- The strategy name, sizing, stops, targets, account record format 9 and Fleet protocol are unchanged.

The offline callback suite passed 155 groups and 3,795 checks. The shared `impl_v47/tests/run_tests.sh` runner compares v2 from `backup_before_v49_1223` with v3 on 18 synthetic one-minute scenarios using the NT8 stub. All 25 round trips matched, including sides, bracket values, quantities and orders. The runner also exercises 36 live and preload cases, a failed log write, 125 forced holds, all three dispatch deadlines and 100 cash-versus-fill races per CPU configuration.

## 2026-12-22 · v2 combined-net cache-only evidence check (SPD-021)

Hardened `OnTrail` and `NetEndsTrail` (from `b943adcae46758d2bfd8917c036813b56c0facbe3b859934c663b98243407bde`) so an unexplained cache-only `observedCash` balance cannot bypass fail-closed rejection on a single combined final net update. 155 groups and 3,791 checks passed with zero failures (`R176` delta-reviewed).

| File | SHA-256 |
| --- | --- |
| `FastEval50K_MFFU.cs` | `9b3a0e8f6ec4983a1a180785944ffb8caf35dddfdb209f584ae866b3d5aeacb3` |

## 2026-12-22 · v2 multi-fill cash settlement

The same fix as in [FastEval50K v48](../impl_v47/CHANGES.md), which describes the live fault, the ordered cash trail and what still latches HOLD. This round shares the v2 label. The previous round's source was `96bb1205c188c9d7049e6b679e50feb9fcebaa0116e1318eff3b5eafb12fb3c8`.

The cash tracking here differs from the standard builds, so three points are specific to MFFU:

- A second gross posting for the same close set `Broken`, which vetoed both FPX and settlement. A complete proof now overrides it. Otherwise it still vetoes.
- In a multi-fill trade the components of an entry fee must complete within 5 ms, as in the standard builds. A single closing fill still accepts entry components at any pace.
- FPX can still go out before the cash of a completed partial close arrives. The standard builds wait for it. This round changes neither.

155 groups and 3,770 checks passed with zero failures, including the 14 shared groups in `impl_v47/tests/CashTrailTests.cs`. The standalone build and the joint build with FastEval50K v48 and FastFunded50K v9 passed Roslyn `-langversion:7.3 -warnaserror+`.

| File | SHA-256 |
| --- | --- |
| `FastEval50K_MFFU.cs` | `b943adcae46758d2bfd8917c036813b56c0facbe3b859934c663b98243407bde` |

## 2026-12-22 · v2 execution latency

Both rounds are the same as in [FastEval50K v48](../impl_v47/CHANGES.md), which describes the startup compilation, the retained clean record, both timing lines and the log-failure behavior. The first round's source was `0fdce63570b62f3cb5ef0dca9015b53fd84f47ef7e62bcdd6ddfc751caacc367`. `TelSubmit` already recorded UTC right before the order call and is unchanged. The restart count of slot entries still reads only `entry return` lines.

141 groups and 3,093 checks passed with zero failures. The standalone build and the joint build with FastEval50K v48 and FastFunded50K v9 passed Roslyn `-langversion:7.3 -warnaserror+`. The Fleet replay accepts both timing lines. In the offline stub the first entry of a process reaches the order call in 9.6 ms instead of 157.8 ms, and the first scheduled exit in 1.0 ms instead of 16.7 ms. Hashes are in [SHA256SUMS](tests/SHA256SUMS).

| File | SHA-256 |
| --- | --- |
| `FastEval50K_MFFU.cs` | `96bb1205c188c9d7049e6b679e50feb9fcebaa0116e1318eff3b5eafb12fb3c8` |

## 2026-12-20 · R171 telemetry corrections

- **B3** When Stage 2 has no verified round-turn rate and no positive finite execution fees, `trade_complete` reports `actualFeeUSD=-1`, `netActualUSD=null` and `driftUSD=null`. Modeled fees and net remain numeric. The calibration HOLD is unchanged.
- **B4** Until the first session line of each run, persisted telemetry uses `no entry: CT session awaiting validation, TELEMETRY_V1 `. This includes the prior session’s `session_eod` after delayed cash arrives. Later telemetry keeps the `waiting: ` prefix.
- **B6** A platform `SessionClose` without a dispatch quote keeps the average fill price and reports `expectedExitPrice=null` and `exitSlipTicks=null`. A weighted benchmark requires a captured price for every exit fill.

The offline NT8 suite passed 73/73 groups and 974 checks with zero failures. The standalone build and both four-strategy builds pairing the MFFU strategies with v46/ff7 and v47/ff8 passed Roslyn `-langversion:7.3 -warnaserror+` with zero errors and zero warnings.

`run_tests.sh` also runs the shared Python replay check against the unmodified Fleet CLI. Ordinary startup and the Friday-to-Monday restart with delayed cash both returned `issues=[]`. Changing only the early `session_eod` prefix back to `waiting: ` reproduced `INCOMPLETE`.

| File | SHA-256 |
| --- | --- |
| `FastEval50K_MFFU.cs` | `0fb779c7dbc0e67ee98678cc3f3fe3d70b0effec951a6730a4d60a0cfbdd1023` |
| `tests/MffuEvalTests.cs` | `b19d7b62d33c360fed5520c344924038c87c2a369330f51a0ec619edcefb1f18` |
| `tests/run_tests.sh` | `350a4d50767f02e2684e4b584561880feaf10a4c603fc800b07a38fdb98739b5` |
| `tests/check_fleet.py` | `c485947529ab0d4edb6a8eb8f5772e1e5571faf8562906434b9baaded25c67de` |

## 2026-12-20 · Live TELEMETRY_V1

- Each booked trade with fills records entry execution count, first-to-last fill span, fill-weighted prices, hold time and fees. Positive slippage means adverse fills. Managed exits use the stop or limit price, and FPX uses the checked bid or ask. Excursions use primary bar highs and lows while exposed plus execution prices. Cash-only trades use the verified round-turn fee.
- Blocked and capped signals count once per trading date, slot, bar and reason. Eval records the effective daily P&L used by the entry stop and target cap, slot limits, and risk or room caps. A target-only reduction keeps the same before and after quantity.
- Rollover records the completed session before updating the floor. Drift is confirmed minus modeled profit. Room uses the lower balance. The opening range width and counters are observations from the running instance. Format 9 is unchanged.
- Safety events use fixed labels. No account values identifying the user, paths or free-form fault messages enter JSON. Telemetry failures never latch HOLD. The startup banners and mandatory log failure handling are unchanged.
- The printed message starts with `TELEMETRY_V1 ` after the timestamp. Fleet rejects an unrecognized bare prefix, so the persisted log uses `waiting: ` before the marker, or `signal skipped, ` for a blocked signal during initial cash reconciliation. Read JSON after the marker. The trade payload omits `alias` as specified. The separate `impl_telemetry/schema.py` reader currently requires that field on trades and rejects them without it.

The offline suite passed 70/70 groups and 953 checks with zero failures. Standalone and four-strategy Roslyn builds with v46/ff7 and v47/ff8 passed under `-langversion:7.3 -warnaserror+` with zero warnings or errors. All 480 synthetic Analyzer comparisons matched the prior source across 10 round trips and 5 byte-identical CSVs, with no telemetry. Unmodified Fleet replay returned no issues on ordinary and delayed-cash startup logs and on execution-fee and cash-only trade fixtures with all four event types.

| File | SHA-256 |
| --- | --- |
| `FastEval50K_MFFU.cs` | `76c5b40e6ee3dd2ea79e25c3dd587d12b05eda2a7017a6305c89d507d5667627` |
| `tests/MffuEvalTests.cs` | `f80893ef4b003f59c97bcef4e07a867d03e1dfe2f9bf71b4a801c2609d54a286` |

## 2026-12-20 · R170 cash reconciliation

- **B1.2** A partial exit can post its commission before gross profit. Debits must decrease monotonically and stay within the fee for the newly closed quantity. The two-micro test follows $50,000.00 → $49,998.10 → $49,997.15 → $50,037.15 and sends FPX for one micro.
- **B1.3** Once a settled exit matches its calculated net, the strategy retains the exact net and observed fee debits for later exits and final reconciliation. The FPX fill adds $10 gross, confirms $50,046.20 and clears the recovery marker. Tests also cover three micros, excess debits and reversals to previously matched balances.
- **B1.4** A stale `Account.Get` read of $49,998.10 after cash events of $49,996.20 and $50,016.20 leaves the closing fee history intact. Dispatch and confirmation still require agreement with the latest event. An unfamiliar cache value remains evidence.

The offline NT8 suite passed all 61 groups and 860 checks. The standalone build and four-strategy builds pairing both MFFU strategies with v47/ff8 and v46/ff7 passed with zero errors and zero warnings under Roslyn `-langversion:7.3 -warnaserror+`.

| File | SHA-256 |
| --- | --- |
| `FastEval50K_MFFU.cs` | `58b717afcba3bd8b0f68a51597bffef9dbaf9a3605921ac724ed72766d3c0487` |
| `tests/MffuEvalTests.cs` | `6228641683db04ff78498921ef1513a80bede367f798b737676a0b7746d1cbc8` |

## 2026-12-20 · Audit Lens 4

- **B1** Verified entry fees can post in components across partial fills, including before execution callbacks. The pending order quantity bounds the debit until settlement. A partial cancellation immediately reduces that bound. A lagging cash cache can delay dispatch without triggering a false reversal.
- Before the 11:15, 14:30 and 15:05 CT exits, confirmed fills must cover the observed debit. Execution-reported fees cap that debit. Cash-only fees must match the configured entry amount within half a cent. Credits, reversals and excess debits still veto dispatch. Reconciliation accepts intermediate entry balances.
- **B5** Live stop-room checks reserve the higher of modeled cost and verified round-turn fees for both ordinary entries and drills. Analyzer sizing, targets and modeled P&L retain `CostPerMicro`.
- **B2** After 60 seconds, a flat calibration trade with matching exposure and settled orders logs one informational note. The original HOLD and recovery marker remain until manual reconciliation. Unresolved exposure or orders still trigger the cleanup fault.

The offline suite passed all 55 groups and 760 checks. It covers two and five fills spaced 20, 200 and 1,500 ms apart, single and four-component fees, pre-fill debits, 30 micros, partial closes and cancellations, cash vetoes, $2.90 sizing and clean versus dirty calibration at 65 seconds.

The standalone and four-strategy joint builds used Roslyn `-langversion:7.3 -warnaserror+` and the offline NT8 stub. Both passed with zero errors and zero warnings.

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
