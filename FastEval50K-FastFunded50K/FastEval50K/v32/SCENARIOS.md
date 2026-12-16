# FastPass50K v32 offline scenarios

**V32 prevented all 256 disputed decisions reproduced on v31.** All 80 separate delayed-entry runs kept the original recovery marker through delivery. Both versions passed all 56 clean controls. The corrected strategy released the simulated disputes that received matching independent terminal evidence.

[Source](FastPass50K.cs) · [Changes](CHANGES.md) · [R111](R111_twenty-eighth_review.md) · [Evaluation](ANALYZER.md) · [Recovery](RECOVERY.md) · [Harness and receipts](v32_harness.zip)

## Startup connection checks

**Both flat starts reproduced the v31 HOLD. Both cleared on v32 with zero authored calls, no HOLD and an unchanged format-9 record.** The harness used the 17:25:25 and 20:36:55 Chicago times from [the first](evidence_1215/1215_sr_abort_172848.txt) and [second](evidence_1215/1215_sr_diag_stop_204059.txt) December 15 logs. Each simulation started flat with nine terminal orders, five executions, $50,565.08 and no scheduled drills. It supplied Connecting for both update values while the bound object showed Connected for both. The prior values are simulated because v31 did not record them.

`startup.sh` passed 2 v31 controls with 12 assertions and **24 v32 groups with 167 assertions**. These totals are separate from the callback and supplemental tables. See `Startup.cs`, `receipts/startup.log` and `receipts/connection-notes.log`.

| V32 exercise | Groups | Observed result |
| --- | ---: | --- |
| Recorded start times | 2 | Permission blocked before the first tick. One clearance on the first tick, no repetition on two more ticks. |
| First tick fails | 4 | Either service down, both down or account connection replaced. Exactly one v31 HOLD from the saved values, even after mutating the event object. Restoring connectivity left the latch set. |
| Object down before first check | 3 | Status, PriceStatus or both down. Immediate loss before log flush. |
| Non-Connected update after first check | 3 | Immediate loss in all three variations despite two Connected object values. |
| Scheduled bar during deferral | 2 | Long and short at 18:30. No entry, attached setup or marker. A connected callback and bar audits could not release the block. No replay at 18:30. Exactly one entry on the next authorized 18:31 bar. |
| Repeated reports and real loss | 2 | The latest deferred pair survived a connected report. A real intervening loss stayed latched even when the deferral cleared. |
| Audit and source controls | 2 | Independent watchdog detection retained its original reason. Null, foreign, historical and terminated updates had no effect. A matching fully connected report was logged. |
| Ordinary signal | 1 | No setup or entry during the wait. A new signal could enter after clearance. |
| Actions already in progress | 4 | Deferral during stop or target setup prevented the next call and left the earlier marker intact. Cancellation and FPX waited for settlement when an entry had already been sent. |
| Queued strategy dispatch | 1 | The timer settled the deferral before dispatch. A subsequent adverse update immediately latched the loss while dispatch was queued. |

The harness compared each emitted text in the account file with Output and the exact expected sequence. The supplied [evening grammar](evidence_1215/log_grammar.py) accepted all 33 diagnostics and 11 clearance lines. None matched a reserved event, contained a forbidden word after case and space normalization, counted as trading, or carried an embedded timestamp. See [Changes](CHANGES.md) for the two message forms. These simulations reconstruct the reported sequence. The actual previous values and connection-object values at callback time on the two historical runs remain unknown.

## R111 comparison

The review supplies sequences and totals without the in-memory driver. `R111.cs` reconstructs them using v31's scheduled primary-bar fixture, available account monitors, one micro and at most one live protective pair. `control.sh` runs the same cases on the two compiler inputs. `matrix111.py` checks the title, first failed assertion on v31, passing assertion counts, ordering and totals. See `receipts/control.log`.

| Section | Disputed v31 outcome | V31 disputes | V32 disputes | V32 assertions |
| --- | --- | ---: | ---: | ---: |
| §2.1 Final quote | 32 initial FPXs and 16 retries on a protective touch | 48 | 0 | 624 |
| §2.2 Early terminal contradiction | Premature zero-fill retirement | 48 | 0 | 432 |
| §2.3 Historical order ID | 16 zero-fill retirements, 16 shortage FPXs, 48 timed FPXs and 16 retries | 96 | 0 | 832 |
| §2.4 Historical execution | 16 timed FPXs and 8 verified retirements | 24 | 0 | 256 |
| §2.5 Shared managed object | 16 zero-fill retirements, 16 retries and 8 verified retirements | 40 | 0 | 584 |
| **Disputed decisions** | | **256** | **0** | **2,728** |
| Separate delayed entries | Marker already removed before delivery | 80 | 0 | 720 |
| Clean controls | 56 groups passed on both sources | 0 | 0 | 656 |

The isolated v31 negative control recorded 56 passes and exactly 336 expected failures in 3,232 assertions. V32 passed **392 groups and 4,104 assertions**. Each failing comparison stops at the first difference in that group.

The reservation starts at 18:30 Chicago on December 15, 2026 for the December 16 trading date. The simulated baseline is $50,565.08 with nine prior orders and five executions. Settings are one micro, 40 stop ticks, 80 target ticks and ten minutes. Calibration uses −1 for both fee properties. The illustrative verified fixture uses $0.94 cash-only entry, $1.88 round turn and zero execution commissions. These are simulated inputs. They do not establish the provider's fees.

Sets of 16 cross long and short, entry reports during or after submission, both fee modes and either initial Working visibility or stop/target selection and report order. Verified retirements use the eight verified combinations. The historical-order breakdown and combinations are reconstruction choices within the review totals.

### What the tests checked

1. **Quote timing.** The fourth read was one tick inside a stop or target. Price moved to the boundary on the next cash read, on the following one, or during retry authorization after a clean refusal. All three position views stayed open and both managed and independent protective rows stayed Working. V32 saw the touch on read five, charged no attempt and withheld the close through a continuing touch. All 24 target cases dispatched exactly once after price returned inside, then completed the applicable accounting. All 16 continuously inside controls dispatched normally.
2. **Terminal entry before callback.** During cancellation, the current Cancelled 0 handle briefly lost its proven ID, showed a replacement ID or changed from Market to Limit. The original terms returned before the actual callback. Without an independent terminal row the marker remained. All 48 released on a matching independent Cancelled 0 row.
3. **Historical orders.** For one position callback, an unsignalled stop or target took the ninth manual order's ID while preserving Cancelled, quantity one, zero filled and zero average. The original row then returned. This prevented all 16 premature cancellations and retirements, 16 shortage exits and 16 timed exits. Separately, after removing that manual row, a current entry or protective leg reused its ID in 32 timed cases. A refused FPX reused it in 16 retry cases. The initial FPX was already dispatched when its ID became visible. V32 withheld the retry.
4. **Historical executions.** A one-micro protective execution without an entry signal replaced historical execution `prior-3` for a position callback. Restoring history left the timed close blocked. Separately, an existing historical execution price changed one tick and returned before final cash. All eight verified reservations stayed marked despite flatness.
5. **Shared references.** A proven Working entry lost its ID and returned as Cancelled 0 on the same account object. A refused or filled FPX temporarily changed quantity from one to two and back on the shared object. Restoration could not clear the dispute. Independent matching terminal rows released all 16 zero-fill reservations, 16 retries and eight verified retirements. The clean controls also passed for 16 undisputed zero-fill entries, 16 shared refusals and eight shared fills. All releases and recoveries are checks inside the groups above.

### Delayed actual micro

The driver repeated all 80 disputed zero-fill decisions separately, recorded both in-memory and durable reservation state, then delivered one signed micro and the sixth execution at 18:30:32 with a fill timestamp of 18:30:15. It checked the original pending signal again after delivery.

| Case | V31 markers before delivery | V32 markers before and after delivery | Observed v32 accounting |
| --- | ---: | ---: | --- |
| Early terminal contradictions | 0/48 | 48/48 | Zero already booked, unassigned execution and ownership lost |
| Historical substitution | 0/16 | 16/16 | Cancellation withheld, one actual entry recorded |
| Shared entry object | 0/16 | 16/16 | Zero already booked, unassigned execution and ownership lost |

**All 80 remained in HOLD with no FPX.** For the 64 booked zero fills the strategy logged `unassigned or wrong-action execution`. The account showed one micro while the strategy ledger remained at zero. A retained marker alone cannot establish protection. Follow the [exclusive handoff and reconciliation procedure](RECOVERY.md).

## Callback regression

| Run | Groups passed | Assertions | Failures | Permutations |
| --- | ---: | ---: | ---: | ---: |
| Original v31 ordinary on v31 | 10,349 | 89,173 | 0 | 360 |
| Original v31 instrumented on v31 | 10,387 | 89,340 | 0 | 360 |
| Extended ordinary on v32 | 10,741 | 93,277 | 0 | 360 |
| Extended instrumented on v32 | 10,779 | 93,444 | 0 | 360 |

Both fresh v31 outputs matched the archived logs byte for byte. After updating the five price-read expectations below, each v32 log starts with every passing v31 result line in order, including the assertion counts and all 376 R108 cases. The same 392 R111 results follow in both runs. The instrumented build inserts timing hooks into a scratch strategy copy. See `cases.log`, `injected.log` and `verify.log` in the harness receipts.

### Unmodified v31 driver on v32

The original fixtures expected the earlier number of price reads. To compile v32, the comparison supplies the two previous-status fields and Connecting enum value in the simulated API. The v31 test cases themselves are unchanged. The extra read affects the clean dispatch paths shown below. Every mutation still occurs at its original read. All order-action assertions remain intact. `source.py` verifies the fixture edits directly against the v31 archive.

| Fixture | Original differences per build | Revised expectation |
| --- | ---: | --- |
| R91 §3.4 FPX wait | 2 | Five when unchanged. Keep three or four otherwise. |
| R92 §3.1 positions, orders and quote | 6 | Five when unchanged, four otherwise, in both assertions. |
| R93 §3.3 refused retry | 2 | Five without a touch or fill, four otherwise. |
| R94 §3.3 settled FPX | 4 | Five for a clean, uncontended retry, four otherwise. |

`prior.sh` and `inherited.py` check these 14 expected failures per build and every unaffected result. See `prior.log`, `original-cases.log` and `original-injected.log`. The maintained suites require zero failures.

## Supplemental runs

| Suite | Groups | Assertions | Failures |
| --- | ---: | ---: | ---: |
| R102 | 9 | 93 | 0 |
| R103 | 6 | 89 | 0 |
| R104 | 18 | 154 | 0 |
| R105 | 32 | 372 | 0 |
| R106 | 14 | 160 | 0 |
| R108 | 34 | 322 | 0 |
| R111 | 46 | 364 | 0 |
| **Total** | **159** | **1,554** | **0** |

The 113 inherited groups include both build diagnostics, active release refusal, stopped lock acquisition, calibration handoff and empty-schedule restart. The 46 new groups are separate from the disputed decisions and clean controls. See `Supplement111.cs` and `receipts/supplement.log`.

- In 16 fifth-read cases, a closing balance, flat position, independent protective fill or platform window appeared during the quote read. Both directions and fee modes withheld FPX without charging an attempt.
- In 16 final order scans, changing only the name, type, limit price, OCO, signal, action or instrument blocked dispatch in both directions. An unchanged copy passed.
- In 14 historical execution checks, a quantity change, duplicate ID, changed attached type, removed attachment or added attachment persisted as a veto after restoration. An unchanged copy or an unchanged null attachment passed.

## Overnight 3 + 4 + 2

**32 groups and 312 assertions passed per extended build.** This is the ordinary 01:00 Chicago path. The harness delivered three, four and two micros for cumulative totals of three, seven and nine. Cases include both directions, synchronous and later fills, and equal or staggered prices.

| Scenario | Passed per build | Result |
| --- | ---: | --- |
| R92 complete protection | 8/8 | Three OCO pairs, 9/9 coverage and one correctly sided nine-micro FPX |
| R92 temporary OCO gap | 8/8 | The second stop lacked OCO for one audit. The exit stayed blocked and the marker remained after restoration. |
| R97 cleanup and restart | 16/16 | One nine-micro close, all six protective cancellations, confirmed cash, retirement and clean restart |

Gross was $90 at equal prices and $86 at staggered prices. Eight restart cases charged no fees. Eight charged $0.94 per micro per side, totaling $16.92. Modeled cost was $18. Confirmed profit, model profit and daily P&L survived restart.

## Harness provenance

The maintained suite starts with [v31](v31_harness.zip). The R111 fixtures and comparison scripts were carried forward from the local `partial_1614` draft after checking the case definitions, counts and inherited changes against the review and archive. The startup suite and the installed v31 export comparison were added for this candidate. All receipts were generated again from local inputs.

## Other checks and limits

- For each of 16 variants per mode, the FPX counts at dispatch and three 31-second intervals were 1,1,1,1 for contradictory, outstanding and null requests, and 1,2,2,2 after clean refusals. The second-refusal notice is unchanged. See `ceiling.log`.
- The historical negative controls from v13 through v31 matched their archived logs. The separate v13 comparison reproduced its six known delayed-completion differences per build. The v14–v31 title comparisons account for the 80 extra R97 refresh checks introduced in v31. See `legacy.log` and `prefixes.log`.
- The v25 fixture rerun reproduced the expected 16 ordinary and 28 instrumented failures with the older economic inputs and 6,832 and 6,870 passing groups with the corrected inputs. See `fixtures.log`.
- The six funded probes and 16 intermediate-cash probes matched v31, including the four premature retirements with fees incorrectly verified as zero. See `limits.log`. All nine synthetic CSVs and all five 3,853-row historical evaluation CSVs matched fresh v31. See [Evaluation](ANALYZER.md).

These are offline observations under specified inputs. The extra quote read narrows a timing window. Provider observations and dispatch remain separate operations. Provider frequency, actual competing fills, Windows locking, multiple drill executions or pairs, partial FPX allocation, collection and worker contention and reconnection require separate qualification. Installed v32 checks and flat-account rehearsal remain open. Normally completed filled calibration with both fee properties at −1 must retain its marker in `commission unverified` HOLD through stopped reconciliation.
