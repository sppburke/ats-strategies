# FastPass50K v33 offline scenarios

**V33 passed all 72 startup groups and all 472 one-micro review groups.** The latter include 256 disputed decisions, 32 delayed deliveries and 184 clean controls. The ordinary and instrumented v33 runs produced identical results for those 472 groups. Both inherited callback logs matched their [v32 receipts](v32_harness.zip) byte for byte.

[Source](FastPass50K.cs) · [R122](R122_twenty-ninth_review.md) · [Changes](CHANGES.md) · [Analyzer](ANALYZER.md) · [Recovery](RECOVERY.md) · [Harness and receipts](v33_harness.zip)

These are offline reconstructions from the review descriptions. R122 did not supply its in-memory tests. The harness uses simulated NinjaTrader services, real strategy callbacks, controllable price, cash, status and time getters, the actual WatchTick method and scratch files. Test counts reflect these fixtures.

## Startup and first timer check

| Build and exercise | Groups passed | Assertions | Unexpected failures |
| --- | ---: | ---: | ---: |
| v31 recorded-start controls | 2 | 12 | 0 |
| v32 original startup suite | 24 | 167 | 0 |
| v33 same 24 scenarios with revised expectations | 24 | 174 | 0 |
| v33 additional R122 checks | 48 | 392 | 0 |
| **v33 total** | **72** | **566** | **0** |

The [17:25](evidence_1215/1215_sr_abort_172848.txt) and [20:36](evidence_1215/1215_sr_diag_stop_204059.txt) December 15 starts reported Connected at startup, then loss with Connecting / Connecting. The harness simulated both live object values as Connected and supplied previous values. The historical logs do not establish those callback-time values. Both controls reproduced v31 HOLD. Each v33 empty drill-only start stayed blocked until a healthy first sample, cleared once with no HOLD, kept the same format-9 record and made zero authored calls.

The inherited cases also cover failed first samples, status changes before and after sampling, scheduled bars, repeated reports, intervening losses, independent audit, foreign sources, ordinary entry, in-flight setup, cancellation, exit and queued dispatch. The v32 scheduled deferral is unreachable under the new gate. The suite checks immediate loss on those inputs and separately tests a skipped scheduled bar during a clean wait. In-flight stimuli now run after the first sample, with paired checks that no reservation or setup could start earlier. Original v32 outcomes run separately on the original compiler input.

| Additional exercises in Startup122.cs | Groups | Observed v33 behavior |
| --- | ---: | --- |
| Single adverse service or trade-enabled Connecting pair | 10 | Empty and scheduled starts reject a single Connecting or Disconnected service. Scheduled and ordinary starts reject Connecting / Connecting even with healthy object values. Recovery leaves the fault latched. |
| Deferred pair and changed first sample | 4 | Either service down, account replaced or connection replaced. Mutating the event object did not change the saved loss reason. Recovery before dispatcher audit did not clear it. |
| Throwing first sample or diagnostic getter | 8 | Both getter positions, with and without a deferral, completed the first check in loss. Healthy and adverse events survived diagnostic failures and printed unavailable values as `?`. |
| Callback and nested timer during sample | 2 | The update latched immediately, without a clearance. Only one timer dispatched. |
| Manual switch at first tick | 2 | Settlement preceded the manual probe. A failed connection check retained the first reason. |
| First tick down without pending event | 2 | Both services tested separately. Loss remained after recovery before the queued audit. |
| Termination before first tick | 2 | Saved loss recorded in account log and Output with a lock, or in Output alone without the lock. |
| Clean scheduled wait, long and short | 2 | No calls, marker or replay of 18:30. One entry at 18:31 after the healthy first check. |
| Stale token, throwing dispatch, repeated eligible updates and ordinary clean start | 4 | Stale timer ignored. Dispatch failure left the connection check complete. Repeated eligible updates cleared once. A new ordinary signal could enter after completion. |
| Scheduled setup, zero fill, final commit and filled micro | 5 | Waiting prevented setup. After completion, loss in stop or target setup halted further calls. Loss before Cancelled 0 or during final replacement kept the marker. Loss after a fill kept the micro marked and blocked FPX. |
| Changed callback binding or service | 6 | Swapped account, replaced connection or unavailable prices latched loss even for a Connected event. No false reconnection evidence. |
| Termination during first sample | 1 | Saved loss, no clearance and no heartbeat after shutdown. |

The unmodified [evening grammar](evidence_1215/log_grammar.py) accepted **86 v33 updates and seven clearances** and the original 33 v32 updates and 11 clearances. No malformed lines, reserved event candidates, trading forms, forbidden normalized text or second timestamps occurred. Four v33 updates exercised the `?` fallback. Account-file and Output copies were compared with expected text where the lock was available. See `receipts/startup.log`, `connection-notes.log` and `v32-connection-notes.log`.

## One-micro review matrix

The scheduled fixture uses the December 15 18:30 Chicago bar for trading date December 16, $50,565.08, nine terminal orders and five earlier executions. Entry size is one micro with a 40-tick stop, 80-tick target and ten-minute hold. Sets of 16 vary direction, synchronous or later callback delivery, fee mode and leg, report order or observation timing. Verified-only sets use eight combinations. Calibration uses −1 for both fees. The verified fixture simulates $0.94 at entry, $1.88 round turn and zero execution commissions. Those figures are test inputs.

| R122 | Disputed v32 outcome | Adverse groups | Clean groups | v33 assertions per build |
| --- | --- | ---: | ---: | ---: |
| §3.1 | FPX on a stop or target touch after quote five, including retry | 48 | 32 | 944 |
| §3.2 | Entry beyond 120 seconds or exit at liquidation | 32 | 32 | 528 |
| §3.3 | Cancelled 0 released after distinct observations merged | 32 | 16 | 304 |
| §3.4 | Older managed entry confirmed itself after rebinding | 16 | 16 | 192 |
| §3.5 | Retry after FPX lost its proven ID before acknowledgment | 16 | 16 | 544 |
| §3.6 | Protective object confirmed itself for timed exit, shortage or verified retirement | 56 | 40 | 1,160 |
| §3.7 | Current protective pair reused historical OCO | 16 | 16 | 288 |
| §3.8 | Amended or unavailable historical commission escaped verification | 40 | 16 | 464 |
| §§3.3–3.4 delayed delivery | Original marker missing before actual fill | 32 | 0 | 224 |
| **Total** | | **288** | **184** | **4,648** |

`control.sh` ran identical stimuli against both compiler inputs. The isolated v32 negative control passed 184 clean cases and stopped at the expected first discrepancy in each of the other 288 groups, with 3,808 assertions executed. V33 passed **472/472** in both builds. `matrix122.py` verifies every title, mode, expected discrepancy, order and total. See `receipts/control.log`, `v32-r122.log`, `v33-r122.log` and `hooked-r122.log`.

1. **Final quote.** Price moved one tick to protection during the first cash read after an inside fifth quote. Both legs stayed Working and all three views showed the open micro. The sixth quote prevented 16 stop exits, 16 target exits and 16 retries without charging a request. Inside controls dispatched on both initial and retry paths.
2. **Clock boundaries.** The last entry cash read advanced age to 120.01 seconds. All 16 entries were withheld with the marker intact. Exactly 120 seconds was allowed. All 16 exits crossing from one millisecond before liquidation to its boundary were withheld. The last instant before it remained available and the recorded send time advanced.
3. **Entry observations and rebinding.** After an apparently clean Cancelled 0 snapshot, the action or signal changed in 16 runs and the instrument changed in 16. In 16 more, an older managed object had a disputed type or signal before a distinct same-ID terminal callback. All 48 kept their markers until independent matching terminal rows arrived. Undisputed original and rebound entries retired normally.
4. **Actual late micro.** In 32 separate runs the simulator delivered the sixth execution at 18:30:32 with a fill time of 18:30:15. V32 had retired all 32 reservations. V33 retained the original pending signal before and after delivery, lost ownership, held and sent no FPX. The actual account showed one micro. A retained marker cannot establish protection.
5. **FPX identity.** A managed Cancelled 0 object lost its ID or showed a replacement before its terminal report. No row or the same restored object left all 16 retries blocked. Each independent matching row released exactly one retry.
6. **Protection.** A shared Working leg lost its OCO in 16 cases or its ID in another 16. A settled cancelled leg changed temporarily to quantity two in 16 shortage and eight verified-cash cases. The same restored object and subsequent absence could not clear the dispute. Independent matching rows allowed the timed exit, shortage exit after the applicable confirmation interval, or verified retirement. Clean shared references passed.
7. **Historical OCO.** Reusing `old-pair-0` withheld all 16 timed exits. The two old terminal legs stayed present. Fresh groups dispatched.
8. **Historical fees.** Eight verified amendments and eight failed reads while flat blocked retirement despite matching new-trade cash. Restoring history after observation did not release the veto. Another 24 entry attempts were withheld on an unreadable or nonfinite baseline or a last-read amendment. Unchanged verified trades retired. Unknown-fee filled calibration still reached `commission unverified` HOLD and retained its marker.

## Maintained regressions

| Run | Groups passed | Assertions | Permutations | Unexpected failures |
| --- | ---: | ---: | ---: | ---: |
| Ordinary v32 and v33, each | 10,741 | 93,277 | 360 | 0 |
| Instrumented v32 and v33, each | 10,779 | 93,444 | 360 | 0 |
| Seven v33 supplemental suites | 159 | 1,554 | — | 0 |

Both archived callback logs were reproduced, including all 392 R111 groups with 4,104 assertions. The v33 driver completes the first timer check before successful ordinary live fixtures. The stale-timer test compares with that initial heartbeat. Five successful quote-count expectations changed from five to six in R91–R94. All original mutations and order-action checks remain. The instrumented build inserts the inherited hooks only in a scratch copy. The separate prior-driver run retains the old counts and verifies precisely 14 expected mismatches per build, split 2, 6, 2 and 4 across R91–R94. See `verify.log`, `cases.log`, `injected.log`, `prior.log` and `original-*.log`.

The supplemental totals by review are R102 9/93, R103 6/89, R104 18/154, R105 32/372, R106 14/160, R108 34/322 and R111 46/364, stated as groups/assertions. These include handoff, stopped release, restart, build identity, fifth-read changes and historical terms. See `supplement.log`.

### Overnight 3 + 4 + 2

**32 groups and 312 assertions passed in each callback build.** The 01:00 Chicago path delivered three, four and two micros for cumulative totals of three, seven and nine in both directions, with synchronous and later fills and equal or staggered prices.

| Exercise | Per build | Result |
| --- | ---: | --- |
| R92 complete protection | 8/8 | Three OCO pairs, 9/9 coverage and one correctly sided nine-micro FPX |
| R92 temporary gap | 8/8 | Second stop missing OCO for an audit. Exit remained blocked and reservation marked after restoration. |
| R97 cleanup and restart | 16/16 | One nine-micro close, six protective cancellations, confirmed cash, retirement and clean restart |

Gross was $90 at equal prices and $86 at staggered prices. Eight restart cases used no fees. Eight used $0.94 per micro per side, totaling $16.92. Modeled cost was $18. Confirmed and modeled profit and daily P&L survived restart.

### Other checks and limits

- For 16 variants per mode, FPX request counts at dispatch and three later intervals were 1,1,1,1 for contradictory, outstanding and null requests and 1,2,2,2 after clean refusals. The second-refusal notice stayed unchanged. See `ceiling.log`.
- Historical v13–v32 negative controls matched the archived logs. The v13 comparison reproduced six known delayed-completion differences per build. Title checks covered v14–v32. The isolated v25 fixture replay reproduced 16 ordinary and 28 instrumented differences on older inputs and 6,832 and 6,870 passes on corrected inputs. See `legacy.log`, `prefixes.log` and `fixtures.log`.
- Six funded probes and 16 intermediate-cash probes matched v32, including four premature retirements with an incorrect verified zero. All nine synthetic CSVs and five evaluation CSVs matched v32. See `limits.log` and [Analyzer](ANALYZER.md) for the funded v10 comparison and strict historical gap.

Offline success cannot establish installed callback timing, Windows locking or provider behavior. R122 §3.9 leaves concurrent delivery, contention, multiple executions or pairs, partial FPX allocation, replay and actual competing fills for separate qualification. The FPX request limit does not prevent a reversal. Installed compilation, loaded-build checks, evaluation exports, supervised empty-schedule testing and a clean scheduled start remain necessary before calibration. Verified observations also require successful calibration and independent fee reconciliation.
