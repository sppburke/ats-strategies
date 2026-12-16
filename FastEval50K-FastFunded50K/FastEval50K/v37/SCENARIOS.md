# FastEval50K v37 offline scenarios

**Both v37 builds passed all 1,143 R130 groups and 7,670 assertions each.** The ordinary and instrumented logs are byte-identical. The same cases on [untouched v36](FastEval50K_v36_original.cs) reproduced 840 adverse results and 303 shared passes. All inherited suites met their expected outcomes.

[Source](FastEval50K.cs) · [R130](R130_thirty-third_review.md) · [Changes](CHANGES.md) · [Historical comparisons](ANALYZER.md) · [Recovery](RECOVERY.md) · [Harness](v37_harness.zip)

## R130 decisions

`R130.cs` runs the scenarios against the maintained simulated NinjaTrader services. `matrix130.py` checks every title in order, the first failing assertion for each adverse v36 case and agreement of the two v37 logs. The instrumented build uses the inherited gate and file replacement hooks on a scratch copy. See `receipts/r130.log`, `v36-r130.log`, `v37-r130.log` and `hooked-r130.log` in the archive. A failure in the v36 control records the previous decision.

| R130 area | v36 adverse | Shared passes | v37 passed per build | v37 assertions per build |
| --- | ---: | ---: | ---: | ---: |
| §2.1 Before snapshot | 96 | 16 | 112 | 576 |
| §2.1 Transient row | 8 | 0 | 8 | 32 |
| §2.1 Original late insertions | 48 | 0 | 48 | 144 |
| §2.2 A–B Empty schedule | 8 | 4 | 12 | 72 |
| §2.2 A–B Scheduled idle audit | 128 | 64 | 192 | 960 |
| §2.2 C Frozen history and prior fees | 136 | 56 | 192 | 984 |
| §2.2 D Duplicates | 32 | 32 | 64 | 384 |
| §2.3 Cash reconciliation | 10 | 5 | 15 | 86 |
| §2.4 Empty retirement and next entry | 40 | 20 | 60 | 360 |
| §2.4 Filled retirement | 32 | 8 | 40 | 520 |
| §2.5 A Idle callbacks | 48 | 16 | 64 | 336 |
| §2.5 B Outstanding FPX | 32 | 16 | 48 | 528 |
| §2.5 C After closing | 96 | 32 | 128 | 1,440 |
| §2.6 Entry permission | 64 | 16 | 80 | 464 |
| §2.6 Active reservation and confirmation | 40 | 16 | 56 | 640 |
| §3.3 Funded v10 | 22 | 2 | 24 | 144 |
| **Total** | **840** | **303** | **1,143** | **7,670** |

The scheduled fixture uses the December 16, 2026 18:30 Chicago bar for trading date December 17. It starts flat with nine terminal orders, five executions and $50,565.08. One micro has a 40-tick stop, 80-tick target and ten-minute hold. Groups of 16 span direction, synchronous or later reporting, visibility or protective reporting order, and unverified or verified fees. An early refusal can prevent a later variant from being exercised. Verified-only groups have eight combinations. Both calibration fee settings are −1. The verified fixture assumes zero reported execution commissions, a $0.94 entry debit and $1.88 round turn. These inputs exercise the model and do not establish the provider's single-micro posting sequence.

### §§2.1–2.2 · History and timing

- An execution appeared during the reconciliation cash read, or a Filled order and execution during the session log. During pre-reservation Simulation authorization the injected evidence was an execution, a Filled terminal order, both together or a cumulative fill on the old manual cancellation. Each of the six cases blocked 16 submissions after marker installation with zero protective setup calls. All 16 unchanged controls entered and retired on Cancelled 0.
- In eight verified cases a new Filled order disappeared during the first historical commission read, after the orders snapshot. The frozen ID remained. All eight kept their markers and refused setup. Re-reading only the current collection would have missed the change.
- For the inherited R97 §2.1-id prior and clean cases and R99 §3.5 reused cases, the historical execution now exists before startup, as specified in R130 §2.8. Entry-time removal and the following identity and replacement tests remain intact. The separate `2.1-late` cases insert the same rows after startup and call the drill directly. All 48 refused before setup with the marker installed.
- Empty schedules, the primary-bar audit and the reservation comparison each detected a one-tick price change, a quantity change, attachment to another order, action change under the same ID, loss of a filled order and its executions, a missing manual cancellation, a missing execution or a missing order identity. Empty schedules reported HOLD across two audits. Idle refusals left the clean record. Reservation refusals preserved the marker.
- Controls accepted a missing order row represented by an unchanged execution attachment, a missing attachment with an independent order, an initially absent OCO becoming available on an attachment, and unchanged history. Initial completeness still requires independent verification.
- A $0.25 historical commission amendment before reservation blocked all eight verified entries with earlyFee. The eight unverified controls skipped that getter and retired clean zero fills. Duplicate historical terminal order IDs during authorization or stop setup blocked 32 entries. All 32 duplicate execution controls remained blocked. These later vetoes retained the marker after setup.

### §§2.3–2.4 · Reconciliation and retirement

- Restarting from a reconciled record with $50,564.14 or NaN caused HOLD before watchdog startup. V36 had generated two successful unheld heartbeats while waiting for cash. Matching cash allowed the clean restart.
- With 18:30 and 19:00 scheduled, a difference or NaN introduced in the first bar's reconciliation blocked both entries, including after the cache recovered. All four direction and fee combinations passed per fault. The four matching controls permitted the second reservation.
- After Cancelled 0 retirement, the account row alone became Filled 1 or a new Filled protective row appeared under the retired signal. Each caused 16 holds and prevented all four attempted second reservations. The cleared file remained unchanged. Matching history allowed the four clean second reservations.
- After verified retirement of a filled trade, a previously cancelled stop contradicted its disposition through a Filled callback, a conflicting state and count in the arguments, an argument-only average or an account-only fill. Each fault blocked further entry in eight cases. The callbacks caused immediate ownership loss. The account-only cases triggered idle HOLD. Eight consistent stop, entry and FPX replays stayed unheld. No late observation recreated the cleared marker.

### §§2.5–2.6 · Exposure and settings

- With cached views flat, a nonflat callback argument or supplied object alone caused immediate idle ownership loss and blocked 16 entries each. An opposite callback after zero-fill retirement also failed immediately in all 16 cases. Flat controls entered.
- While one FPX was outstanding, an opposite argument or object alone caused immediate ownership loss before the closing execution. Original-side lag remained permissible.
- After closing, the tests injected opposite PositionAccount, direct, combined or strategy views, a foreign row, or opposite PositionAccount during a separate flat callback. Each caused immediate ownership loss despite later flat views and matching cash. Verified and unverified markers remained. The v36 foreign-row cases had already retained the marker but missed immediate ownership loss. Original-side lag in either account view preserved normal settlement.
- During the tenth active-reservation cash read, a changed DrillAccount, cost from 2 to 0, round-turn fee or entry debit each prevented 16 submissions. The marker remained. Fixed settings permitted one entry and zero-fill retirement.
- After entry, switching calibration fees to 1.88 and 0.94, changing verified model cost or changing the configured account caused a settings HOLD. The outstanding exit still completed under supervision. Eight further verified cost changes during ConfirmTrade prevented commitment. Clean verified trades retired and clean filled calibrations retained the expected `commission unverified` HOLD. All disputed cases retained the marker.

### §3.3 · Historical simulation

Each of 11 contradictory sequences was tested long and short at the v10 payout boundary. V36 accepted all 22 disputed payments. Both v37 builds withheld all 22 and preserved both clean $500 rows. See [the funded evidence table](ANALYZER.md#funded-alias-cases) for the individual conflicts and the inherited §3.4 control.

## Inherited v36 regressions

| Exercise | Groups | Assertions | Result |
| --- | ---: | ---: | --- |
| Ordinary callbacks | 10,741 | 93,277 | Exact v36 log, 360 permutations |
| Instrumented callbacks | 10,779 | 93,444 | Exact v36 log, 360 permutations |
| R122, each build | 472 | 4,648 | Exact v36 log |
| R124, each build | 762 | 7,164 | Exact v36 log |
| R126, each build | 702 | 5,743 | Exact v36 log |
| R128, each build | 922 | 7,773 | Exact v36 log |
| Startup | 72 | 566 | All titles and checks preserved |
| Seven supplemental suites | 159 | 1,554 | All titles and checks preserved |
| Historical delivery, each build | 4 | 16 | Both single and duplicate observations preserved |

The older R122, R124, R126 and R128 controls reproduced 288, 490, 493 and 602 expected differences on v32, v33, v34 and v35 respectively. R124 includes 48 missing seventh samples. R128 includes 128 sampling probes. See [the retained cases](v36_SCENARIOS.md) and `verify.log`, `control.log`, `review.log`, `r126.log`, `r128.log` and `supplement.log`.

### Overnight 3 + 4 + 2

Both callback builds passed **32 groups and 312 assertions each**, included in the totals above. Three fills reached three, seven and nine micros at 01:00 Chicago. The tests varied side, synchronous versus later delivery and equal versus staggered prices.

| Case | Passed per build | Decision |
| --- | ---: | --- |
| R92 complete | 8/8 | Three OCO pairs, 9/9 coverage, one correctly sided nine-micro FPX |
| R92 temporary gap | 8/8 | Missing OCO on the second stop blocked exit. The marker remained after restoration. |
| R97 cleanup and restart | 16/16 | One nine-micro close, six protective cancellations, confirmation, retirement and clean restart |

Gross was $90 at equal prices and $86 at staggered prices. Eight restart cases had zero fees. Eight used $0.94 per micro per side, totaling $16.92. Modeled cost was $18. Confirmed profit, modeled profit and daily P&L survived restart.

### Startup, diagnostics and scope

The [17:25](evidence_1215/1215_sr_abort_172848.txt) and [20:36](evidence_1215/1215_sr_diag_stop_204059.txt) December 15 starts do not establish the live object values at notification time. Scheduled starts remain ineligible for deferral. Both v31 and all 24 v32 startup controls reproduced. The 72 v37 cases include the first timer check, binding and service failures, manual handoff, shutdown and a missed scheduled minute. The existing 86 connection updates and seven clearances matched v36 in order after timestamp removal. See [the exact grammar audit](CHANGES.md#exact-literal-audit).

- The four FPX modes passed 16 variants each. Counts at dispatch and three later intervals were 1,1,1,1 for contradictory, outstanding and null requests and 1,2,2,2 for clean refusals.
- Both v33 controls reproduced the archived logs. With the names and seeded history adjusted, v37 showed exactly the 14 expected old quote-count differences per build. Historical v13–v32 controls matched their archives and the v13 driver retained its six expected differences per candidate build. Ordered title checks covered v14–v36. The v25 fixture replay reproduced 16 and 28 old-input differences and 6,832 and 6,870 corrected passes. See `ceiling.log`, `prior.log`, `legacy.log`, `prefixes.log` and `fixtures.log`.
- Six funded and 16 intermediate-cash probes matched their prior outcomes. Incorrectly verifying a zero fee can still retire at intermediate gross cash. Service loss before notification and fee changes during the last cached balance read can escape earlier observations. See `limits.log` and the R128 interval controls.

Offline substitutes cannot establish installed callback sequencing, Windows file sharing or provider history completeness. The overnight regressions do not qualify unrestricted multi-fill operation. R130 §§2.7–2.9 remain outside the code changes. Installed compilation, module verification, historical regressions, flat-account checks and supervised calibration remain separate. See [Recovery](RECOVERY.md).
