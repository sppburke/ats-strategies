# FastEval50K v39 offline scenarios

**Both builds passed all 782 R133 groups and 6,600 assertions each.** Of these, 760 exercise simulated live callbacks and 22 exercise historical funded settlement. The ordinary and instrumented logs match byte for byte. The untouched v38 control produced 492 expected failures and 290 shared passes. The inherited suites retained all cases.

[Review](R133_thirty-fifth_review.md) · [Changes and literal audit](CHANGES.md) · [Replay results](ANALYZER.md) · [Recovery](RECOVERY.md) · [Harness](v39_harness.zip)

## R133 results

The ordinary build compiles the strategy in place. The instrumented build inserts the inherited gate and file-replacement hooks in a scratch copy. `matrix133.py` checks the title, order, result and specific first failed check for every v38 case. Shared passes include clean controls and contradictions v38 already refused. See `receipts/r133.log` and the three `*-r133.log` files.

| R133 section | v38 differences | Shared passes | v39 passes per build | Assertions per build |
| --- | ---: | ---: | ---: | ---: |
| §2.1 First reconciliation | 32 | 16 | 48 | 192 |
| §2.1 Latest event with automatic baseline | 32 | 16 | 48 | 240 |
| §2.2 A Initial inventory | 160 | 16 | 176 | 528 |
| §2.2 B Learned and saved groups | 32 | 48 | 80 | 544 |
| §2.3 Returning attachment or row | 64 | 80 | 144 | 1,440 |
| §2.4 Protective closing evidence | 16 | 32 | 48 | 448 |
| §2.5 A Earlier visibility | 32 | 0 | 32 | 320 |
| §2.5 B Retired order | 32 | 48 | 80 | 1,040 |
| §2.5 C Retired execution | 32 | 16 | 48 | 976 |
| §2.6 Retired duplicates and averages | 40 | 16 | 56 | 784 |
| §3.3 Funded simulation | 20 | 2 | 22 | 88 |
| **Total** | **492** | **290** | **782** | **6,600** |

The evening fixtures use December 16, 2026 at 18:30 Chicago, trading date December 17, with 19:00 as the second slot. They begin with nine historical orders, five executions and $50,565.08. The 16 variants cross long and short, synchronous and later entry reports, a scenario-specific alternative, and unverified versus verified costs. The alternative selects an empty or scheduled start, an attachment, a protective leg, report order or observation point. A refusal has no ensuing entry callback. Eight-way filled-retirement cases use verified economics. The mock $1.88 round turn and $0.94 entry debit are fixture values. Unverified fills retain the recovery marker for stopped reconciliation.

### First reconciliation and inventory

- **§2.1** During the first cash getter, remove the manual cancellation or send a contrary cash event followed by a correct event without changing the cache. Restore the cancellation before the first timer audit. V38 saved all 32 disputed records, entered on all eight scheduled history restorations and held the cash cases on the next audit. V39 wrote no disputed record or successful session message. All 16 clean cases initialized. With the start balance set to zero for a separate test, the idle dispute flag stayed clear. A different or nonfinite latest event still blocked all 32 saves. All 16 matching controls passed.
- **§2.2 A** V39 refused every independent attachment showing quantity 10 instead of 9, Cancelled 0 against a fill, or an unrelated protective OCO. Blank IDs, zero quantities, zero or NaN execution prices and terminal attachments with too few fills or more fills than quantity prevented an initial record. A never-attached execution allowed initial flat reconciliation but stopped the scheduled reservation with its marker installed. Matching independent attachments allowed entry.
- **§2.2 B** Assign the same first nonempty OCO to different historical market orders through their attachments only. All 16 collisions blocked entry. Distinct groups allowed it. After learning a group and detaching the historical order, v38 dispatched 16 timed exits on group reuse and retired all eight verified trades. V39 dispatched none and kept the markers. Reusing a saved group was also blocked. An unrelated new pair remained usable.

### Timed exits and closing exposure

- **§2.3** The clean control and the R131 unchanged order return each dispatched 16 of 16 timed exits. Each of four additional cases went from zero exits on v38 to 16 on v39. These covered an established link returning to its original execution, a terminal order initially represented only by attachments, empty OCO becoming null and a first consistent nonempty OCO. Verified trades retired and calibration trades held for unverified commission. Detaching a previously attached original during the trade, introducing the link only on a replacement execution, or changing the returning quantity kept all 48 exits blocked.
- **§2.4** With a protective execution visible in the collection while order views still showed Working, an opposite position callback caused immediate ownership loss in all 16 cases. Delivering the genuine report, execution, flat position and final cash did not clear a marker. V38 missed all 16 and retired the eight verified trades. A protective account order already showing Filled produced the same veto in both builds. Original-side lag remained permissible for both legs.

### Repeated observations

- **§2.5 A** Remove an observed zero-fill entry before the cancellation callback, or remove a previously visible entry execution or cancelled stop before final cash confirmation. All 32 first reservations retired. V38 entered again in all 32. V39 refused all 32 second entries and left the cleared first record intact.
- **§2.5 B** A terminal Cancelled 0 order known only through its managed callback appeared unchanged during the second setup or while the second micro was protected. All 16 of each permitted the second entry and timed exit. All 16 clean controls did too. A changed quantity on the same ID blocked setup or exit, as appropriate.
- **§2.5 C** The first entry execution reached the strategy by callback alone. When it appeared during the next setup or open trade, v38 encountered the missing dictionary key in all eight variants at each point. V39 accepted both sequences, protected the second trade and dispatched its correctly numbered timed exit. A matching independent copy also passed. Changed execution prices blocked second setup or exit. A changed commission established a fee fault, allowed the timed close and prevented marker clearance.
- **§2.6** Repeat a retired execution with unchanged callback arguments. Changing the object's price by a tick, quantity to two, attached order quantity to two or object execution ID caused ownership loss and blocked all 32 second entries. Eight exact duplicates permitted the second entry. An unavailable zero average subsequently supplied at the single fill price also allowed all eight second entries. A one-tick discrepancy remained a veto.

### Funded settlement

**§3.3** Both directions covered ten disputes and one clean simulated payment. V39 withheld all 20 disputed $500 rows and preserved both clean payouts. The [Analyzer report](ANALYZER.md#r133-33-funded-simulation) itemizes the conflicts and settlement checks.

## Inherited v38 regressions

| Exercise | Groups | Assertions | Result |
| --- | ---: | ---: | --- |
| Ordinary callbacks | 10,741 | 93,277 | Exact v38 log, 360 permutations |
| Instrumented callbacks | 10,779 | 93,444 | Exact v38 log, 360 permutations |
| R122, each build | 472 | 4,648 | Exact v38 log |
| R124, each build | 762 | 7,164 | Exact v38 log |
| R126, each build | 702 | 5,743 | Exact v38 log |
| R128, each build | 922 | 7,773 | Exact v38 log |
| R130, each build | 1,143 | 7,670 | Exact v38 log |
| R131, each build | 886 | 6,494 | Exact v38 log |
| Startup | 72 | 566 | All titles and checks preserved |
| Seven supplemental suites | 159 | 1,554 | All titles and checks preserved |
| Historical delivery, each build | 4 | 16 | Single and duplicate observations preserved |

The existing assertion counts, case order and fixture timings were preserved. The harness updated build labels and input paths. R96 and R97 delayed-execution checks, R103–R106 zero-fill releases and the R111 independent replacement veto still pass. The v32 through v37 controls reproduced 288, 490, 493, 602, 840 and 612 expected differences respectively. R124 includes 48 absent seventh samples. R128 retains 128 sampling probes. See [the inherited cases](v38_SCENARIOS.md), `verify.log`, `control.log`, `review.log`, `r126.log`, `r128.log`, `r130.log`, `r131.log` and `supplement.log`.

### Overnight 3 + 4 + 2

Both callback builds passed **32 groups and 312 assertions each**, included in the totals above. Three fills reached three, seven and nine micros at 01:00 Chicago. The tests varied side, synchronous versus later delivery and equal versus staggered prices.

| Case | Passed per build | Decision |
| --- | ---: | --- |
| R92 complete | 8/8 | Three OCO pairs, 9/9 coverage, one correctly sided nine-micro FPX |
| R92 temporary gap | 8/8 | Missing OCO on the second stop blocked exit. The marker remained after restoration. |
| R97 cleanup and restart | 16/16 | One nine-micro close, six protective cancellations, confirmation, retirement and clean restart |

Gross was $90 at equal prices and $86 at staggered prices. Eight restart cases had zero fees. Eight used $0.94 per micro per side, totaling $16.92. Modeled cost was $18. Confirmed profit, modeled profit and daily P&L survived restart.

### Startup, diagnostics and scope

The [17:25](evidence_1215/1215_sr_abort_172848.txt) and [20:36](evidence_1215/1215_sr_diag_stop_204059.txt) December 15 starts do not establish the live object values at notification time. Scheduled starts remain ineligible for deferral. Both v31 and all 24 v32 startup controls reproduced. The 72 v39 cases include the first timer check, binding and service failures, manual handoff, shutdown and a missed scheduled minute. The existing 86 connection updates and seven clearances matched v38 in order after timestamp removal. See [the exact grammar audit](CHANGES.md#exact-literal-audit).

- The four FPX modes passed 16 variants each. Counts at dispatch and three later intervals were 1,1,1,1 for contradictory, outstanding and null requests and 1,2,2,2 for clean refusals.
- Both v33 controls reproduced the archived logs. With the names, seeded history and R93 fee timing adjusted, v39 showed exactly the 14 expected old quote-count differences per build. Historical v13–v32 controls matched their archives and the v13 driver retained its six expected differences per candidate build. Ordered title checks covered v14–v38. The v25 fixture replay reproduced 16 and 28 old-input differences and 6,832 and 6,870 corrected passes. See `ceiling.log`, `prior.log`, `legacy.log`, `prefixes.log` and `fixtures.log`.
- Six funded and 16 intermediate-cash probes matched their prior outcomes. Incorrectly verifying a zero fee can still retire at intermediate gross cash. Service loss before notification and fee changes during the last cached balance read can escape earlier observations. See `limits.log` and the R128 interval controls.

Offline substitutes cannot establish installed callback sequencing, Windows file sharing or provider history completeness. The overnight regressions do not qualify unrestricted multi-fill operation. R133 §§2.7–2.9 remain outside the code changes. Installed compilation, module verification, historical regressions, flat-account checks and supervised calibration remain separate. See [Recovery](RECOVERY.md).
