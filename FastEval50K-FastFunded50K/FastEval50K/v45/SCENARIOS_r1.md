# FastEval50K v45 offline scenarios

[Changes and log audit](CHANGES.md) · [Strategy](FastEval50K.cs) · [Reproducible harness](v45_harness.zip)

**All 49 new cases passed on the delivered source with 414 assertions.** A fresh v44 run passed its 49 baseline expectations with 393 assertions. The clock-controlled v45 run passed the same 49 plus two timing boundaries with 426 assertions. All inherited suites passed. Every account and cash value here belongs to the offline DEMO simulation.

## 17 December replay

`Burst45.cs` drives a type 1 ordinary night reservation for the 18 December trading date. It uses the [masked strategy log](evidence_1217/cal_state_read_after_b6_masked.txt#L98) and [reconciled rows](evidence_1217/cal_reconcile_CAL_masked.txt). The stop case replays the following prices, execution times and nine balances. Cash times below come from the embedded UTC stamps converted to Chicago time.

| 17 Dec CT | Observation | Cash |
| --- | --- | --- |
| Before entry | One micro, verified round turn 1.88, entry debit 0.94, modeled cost 2 | 50565.08 |
| 18:30:00.236 | Long fill at 27465.25, stop 27455.25, target 27485.25 | 50565.08 |
| 18:30:01.2364576 | CashValue #1–4 | 50564.73 → 50564.54 → 50564.53 → 50564.14 |
| 18:30:13.385 | Stop fill at 27455.00, gross −20.50 | 50564.14 |
| 18:30:14.3717329 | CashValue #5–8 | 50563.79 → 50563.60 → 50563.59 → 50563.20 |
| 18:30:14.3862444 | CashValue #9 | **50542.70** |

The stub reports zero execution commission on both fills. Each side debits 0.35, 0.19, 0.01 and 0.39. The driver checks the hint after every entry component and after a watchdog tick, both bracket prices, execution sequence 4, one booking, nine cash log entries and the on-disk record. After #8 the marker is still present. At settlement the confirmed change is −22.38 and the model and daily changes are each −22.50. Both pending fields clear.

| Ordinary exit | v44 | v45 | Final cash | Model P&L |
| --- | --- | --- | ---: | ---: |
| Recorded stop at 27455.00 | Hint at #2, replacement refused | No pre-exit hint, committed | 50542.70 | −22.50 |
| Target at 27485.25 | Hint at #2, replacement refused | No pre-exit hint, committed | 50603.20 | +38.00 |
| Timer at 08:30 CT, fill 27467.25 | Dispatch blocked | One FPX, committed | 50567.20 | +2.00 |
| Slot-end bar at 08:30 CT, fill 27467.25 | Dispatch blocked | One FPX, committed | 50567.20 | +2.00 |

Only the stop occurred in the supplied evidence. The alternatives use the same fee components and synthetic fills. For the two FPX runs the clock advances to the ordinary night deadline on 18 December. The driver checks no early exit, the requested reason, signal, direction, market type, exact quantity and no duplicate submission. To exercise the separate bar branch it delivers the 08:30 bar with the playback clock one millisecond short of the deadline. Otherwise the watchdog inside `OnBarUpdate` would dispatch first. Neither test forces a hint or sets the deadline field.

## Further cash tests

| Groups | Cases | Checks |
| --- | ---: | --- |
| R3 and variants | 6 | Four ordinary exits above and two scheduled drill controls below |
| Entry veto | 12 | Excess including just over half a cent, credit below and above baseline, restoration, delayed second burst, one filled of three reserved, first component before fill, both settings unknown, cash-only disabled, nonzero commission, invalid event |
| Settlement veto | 16 | Excess or short exit fee, reversal, restoration, delayed fee, extra movement around gross, gross first, bad cache, exit debit before fill, missing or incomplete entry, separated or reversed entry sequence |
| Posting variants | 10 | Single postings, combined exit, asymmetric fees, zero entry fee, three micros, funded v10, half-cent boundaries on each side, duplicate event, sub-cent tail |
| Partial target | 2 | Exact net after one of three micros closes permits the residual two-micro FPX with one entry burst. A gross-only amount stays blocked. |
| Closing event and cache | 2 | Either one alone leaves the marker and triggers the existing 60-second timeout |
| Next reservation | 1 | After a combined settlement a new trade has its own burst window |

The same adverse inputs run against v44 and v45. An entry veto prevents the requested managed action. It does not create a new permanent HOLD. For example, a separated debit within the entry allowance still blocks the FPX, yet a subsequent bracket fill with a single combined posting can retire under the original rules. All 16 off-path settlement cases keep the original recovery record and state-write HOLD even after cash reaches the correct final value.

The direct builds use the real monotonic clock for the burst window. The scratch build substitutes only the timestamp reading and drives it from the replay. A debit exactly 5 ms after the first qualifies. One counter tick later it fails, even with a repeated cache read and another component at 4 ms. A 20 ms gap also fails in both direct builds. See `receipts/burst-44.log`, `burst-45.log` and `burst-clock.log`.

## Calibration evidence for v45

The two scheduled controls give identical results on both builds. With unknown fees the stop generates the original commission HOLD, the additional 60-second timeout and the stopped recovery marker. With verified settings the drill retains its original hint and can commit the bracket close. Each build also passes all 195 inherited Wednesday calibration cases with 2,921 assertions. [The source audit](CHANGES.md#calibration-evidence-for-v45) covers the unchanged drill logic and record format.

## Inherited coverage

The Round43 C2 split case sends two immediate amounts totaling 2.82 after a single three-micro fill. The 12 combinations of slot, direction and account mode therefore change from a blocked request on v44 to one exact FPX on v45. The version-specific assertion keeps those same inputs. A second v45 run uses the archived assertions with only a 20 ms gap added between those debits. All 520 cases pass there as well. Matching case names and counts alone do not describe the difference. See `Round43.cs`, `round43.sh` and `receipts/separated-round43.log`.

| Suite | Groups | Assertions | Comparison |
| --- | ---: | ---: | --- |
| Inherited startup | 72 | 566 | Same as v44 after build label |
| C4 | 80 | 854 | Same as v44, 42 expected differences on v43 |
| Direct callbacks | 10,741 | 93,277 | Exact v44 result log, 360 permutations |
| Instrumented callbacks | 10,779 | 93,444 | Exact v44 result log, 360 permutations |
| Round43 | 520 | 2,872 | Twelve immediate C2 outcomes as above |
| Multi42 | 520 | 2,356 | Exact v44 result log |
| Boundary42 | 136 | 584 | Exact v44 result log |
| Wednesday calibration | 195 | 2,921 | Same as v44 and v43 |
| R122, R124, R126, R128, R130, R131, R133, R135, R137 | 7,277 | 60,712 | Per build, direct and instrumented logs match |
| Supplements R102–R111 | 159 | 1,554 | Includes both build messages |
| Historical delivery | 4 | 16 | Per build, existing duplicate behavior retained |
| Funded and intermediate cash observations | 22 | 160 | Existing limitations reproduced |

The audit verifies both old archive manifests, the nine seeded exports, all 23 R143 blocks with the R144 correction, the historical v42 control and the original pre-correction fixture receipts. The three A4 messages match the original masked capture in the sibling v44 folder, archived v44 diagnostics and all three occurrences in the masked 17 Dec log. The harness includes those three lines for standalone receipt checks.

## Historical replay

Every evaluation configuration processed 2,670,437 primary bars across 1,965 dates with 2,368 modeled accounts, 958 passes and ten session-end cancellations. Each CSV matches fresh and archived v44 and archived v43 byte for byte. The common SHA-256 is `43e68cf7bf40c582506365d6296b4b2e083e0c76399cc727beb5fbdde9fcc937`.

| Configuration | Trades | Changed fields |
| --- | ---: | ---: |
| Baseline | 3,853 | 0 / 53,942 |
| Documented extreme | 3,853 | 0 / 53,942 |
| Archived queue | 3,853 | 0 / 53,942 |
| Maximum cash-only | 3,853 | 0 / 53,942 |
| Installation queue | 3,853 | 0 / 53,942 |

All six v10 trade and payout files match v44 byte for byte. The diagnostic comparison also matches all 37,956 common trade fields and 180 payout fields in the original v10 references.

| Funded v10 | Trades | Simulated payouts | Result |
| --- | ---: | ---: | --- |
| Strict through 2020-09-09 | 431 | 0 | Complete |
| Strict full range | 432 | 0 | Same missing 2020-09-10 session end, final settlement withheld |
| Diagnostic full range | 3,163 | 45 | Complete with four existing exceptions |

The other missing session ends remain 2020-09-11, 2020-10-23 and 2025-08-29. The harness also replays funded presets 0, 1 and 5 and compares both 15 December evaluation exports after line-ending normalization.

## Reproduction

Extract [v45_harness.zip](v45_harness.zip) into a fresh subdirectory here. From its `offline-v45` directory run `sha256sum -c --quiet SHA256SUMS` and `python3 -B check45.py`. The enclosed README covers focused tests and the full `bash verify.sh` rebuild.

Roslyn compiled the strategy alone as C# 7.3 with warnings treated as errors against the offline service substitutes. No NinjaTrader installation or provider connection was used. The callback fixtures reproduce the specified events and balances. They cannot establish actual provider scheduling or an installed module ID.
