# FastEval50K v38 offline scenarios

**Both builds passed all 886 new groups and 6,494 assertions each.** The same scenarios exposed 612 adverse outcomes on the untouched v37 input and produced 274 shared passes. Each v38 build also passed every maintained v37 group. Of the new cases, 864 exercise live-mode callbacks with substitutes. The other 22 exercise funded historical settlement.

[Review](R131_thirty-fourth_review.md) · [Changes and literal audit](CHANGES.md) · [Replay results](ANALYZER.md) · [Recovery](RECOVERY.md) · [Harness](v38_harness.zip)

## R131 results

The ordinary build uses the unchanged strategy file. The instrumented build adds the existing test hooks to a scratch copy. Their R131 result logs were byte-identical. The v37 column counts failures against the new assertions. Shared passes include clean controls and adverse inputs already refused correctly. `matrix131.py` checks each case title, result and first v37 difference in order.

| R131 section | v37 adverse | Shared passes | v38 groups passed per build | Assertions per build |
| --- | ---: | ---: | ---: | ---: |
| §2.1 Reservation | 128 | 32 | 160 | 800 |
| §2.1 Callback capture | 16 | 16 | 32 | 304 |
| §2.2 Setup | 48 | 16 | 64 | 368 |
| §2.2 Open position and settlement | 32 | 64 | 96 | 1,056 |
| §2.3 A Scheduled OCO | 32 | 32 | 64 | 288 |
| §2.3 A Empty schedule | 16 | 16 | 32 | 144 |
| §2.3 B Idle historical fee | 8 | 8 | 16 | 80 |
| §2.3 C First rollover audit | 8 | 8 | 16 | 80 |
| §2.4 Retired inventory | 104 | 24 | 128 | 1,640 |
| §2.5 A Scheduled idle views | 32 | 16 | 48 | 192 |
| §2.5 A Empty schedule | 16 | 8 | 24 | 96 |
| §2.5 B Protective closing interval | 96 | 16 | 112 | 1,024 |
| §2.6 Configuration | 56 | 16 | 72 | 312 |
| §3.3 Funded simulation | 20 | 2 | 22 | 110 |
| **Total** | **612** | **274** | **886** | **6,494** |

The scheduled fixtures use the December 16 Chicago evening, December 17 trading date, nine original orders, five executions and $50,565.08 starting cash. The 16-way cases vary direction, entry callback timing, a stop/target or evidence variant, and verified versus unverified fees. A refused entry has no entry callback. The eight-way cases fix one dimension. Empty schedules disable the cash-only entry debit. The harness includes additional tests of the specified guards beyond the review's 672 live probes, including null rows, late visibility, individual price arguments and alternate sources of protective evidence.

### §§2.1 and 2.2

- During Simulation authorization, inject a filled row with blank ID, an extra row without ID, an unrelated working order, conflicting duplicate order or execution with the original last, or a blank execution ID. Remove it at the first selected setup call. V37 entered in all 96 variants. V38 retained the marker and refused before either setup call. A persistent blank-ID fill was refused on both versions. Null orders and executions now also leave a durable marker. Clean snapshots entered and cancelled normally.
- Expose an identical historical duplicate only during the open position callback. V37 dispatched in all 16 cases and the eight verified cases retired. V38 retained the evidence and withheld all 16 exits. Unchanged callbacks allowed the timed exit.
- Remove an execution, the manual cancellation or the original filled entry and all three fills during stop or target setup. All 48 submissions were withheld. Removing the order alone with the three attachments intact still allowed entry.
- With an established micro, remove an execution or the manual cancellation through confirmation. Supervision continued and the timed exit remained available. All 16 verified disputes kept their markers. Calibration controls also retained theirs. Removing and restoring intact evidence before confirmation remained permissible.
- Reserve with the historical FPL1 order represented by attachments. All 16 unchanged returns allowed the timed exit. V37 lost ownership on these returns. Both versions refused changed returns. Uninterrupted controls settled according to their fee configuration.

### §§2.3 and 2.4

- A historical attachment acquired OCO A, passed an idle audit and then acquired B. A separate test removed the order row and assigned a historical protective OCO to its entry attachment. Both disputes triggered HOLD on scheduled and empty runs. The first compatible OCO and a permitted detached attachment remained valid.
- A commission amendment lasted for one idle audit and was then restored. All eight verified cases refused the later entry. The eight unverified controls made no historical fee query and remained eligible.
- Removing the manual cancellation at the first rollover bar held all eight disputed runs at the prior durable date. All eight clean runs advanced.
- After verified retirement, remove the visible entry execution or cancelled stop, alter an attachment's quantity, terminal state, OCO or average, or change protective callback quantity and stop together. The second scheduled entry was blocked in each case. Separate argument probes covered quantity, stop and limit. Additional probes removed an execution during the second authorization and removed a cancellation after it first became visible during idle operation.
- Removing an observed zero-fill order also prevented reentry. Callback-only cancellation and an intact verified first trade allowed the second reservation. A retired commission amendment remained a veto. An idle dispute after retirement leaves the previous cleared record intact. An omission first seen at the next reservation leaves the new marker in place.

### §§2.5 and 2.6

- A flat callback coincided with transient exposure in PositionAccount or Account.Positions. Ownership loss persisted after the views returned to flat. Fully flat controls passed on scheduled and empty starts.
- After protective Filled and before applying its execution, the harness delivered opposite signed position evidence, opposite PositionAccount during an audit, or opposite PositionAccount during the order callback. All 48 review variants established immediate ownership loss. The verified cases retained their markers through closing and cash delivery. The extra cases use foreign exposure, a protective account row or execution-first delivery. Original-side lag remained permissible. The inherited provisional opposite-view controls still passed.
- After startup the harness reversed direction, changed the stop from 40 to 400, changed target or cost, or switched calibration to 1.88 and 0.94. Each changed run withheld entry. The v37 fee mutation allowed automatic retirement. With an empty schedule, switching off DrillOnly could no longer authorize an ordinary decision supplied directly or bypass the initial SubmitLive guard. Fixed empty runs stayed idle. Unchanged scheduled calibrations reached the unverified-commission HOLD with the marker intact.

### §3.3

Both directions covered ten conflicts and a clean settlement each. V38 withheld every disputed $500 simulated payout and preserved both clean payouts. [Analyzer](ANALYZER.md#r131-33-funded-simulation) lists the ten cases and the pre-settlement and file checks. The synchronous managed-return limitation in §3.4 is unchanged.

## Inherited v37 regressions

| Exercise | Groups | Assertions | Result |
| --- | ---: | ---: | --- |
| Ordinary callbacks | 10,741 | 93,277 | Exact v37 log, 360 permutations |
| Instrumented callbacks | 10,779 | 93,444 | Exact v37 log, 360 permutations |
| R122, each build | 472 | 4,648 | Exact v37 log |
| R124, each build | 762 | 7,164 | Exact v37 log |
| R126, each build | 702 | 5,743 | Exact v37 log |
| R128, each build | 922 | 7,773 | Exact v37 log |
| R130, each build | 1,143 | 7,670 | Exact v37 log |
| Startup | 72 | 566 | All titles and checks preserved |
| Seven supplemental suites | 159 | 1,554 | All titles and checks preserved |
| Historical delivery, each build | 4 | 16 | Single and duplicate observations preserved |

R131 §2.8 described three necessary fixture adjustments. R93 §3.1 now establishes the intended fee before startup. The 16 R122 §3.8 unreadable or nonfinite fee cases require the earlier idle veto. In R130 §§2.2 C–D, eight verified fee changes require an idle veto and 32 reservation duplicates require a marker before setup. Setup-time duplicates keep their later checks. No inherited case was removed. The v33 compatibility run applies the same R93 setup timing while preserving its original quote-count expectations.

The v32–v36 controls reproduced 288, 490, 493, 602 and 840 expected differences respectively. R124 includes 48 absent seventh samples. R128 includes 128 sampling probes. The R130 control passed 303 groups on v36. See [the retained cases](v37_SCENARIOS.md) and `verify.log`, `control.log`, `review.log`, `r126.log`, `r128.log`, `r130.log` and `supplement.log`.

### Overnight 3 + 4 + 2

Both callback builds passed **32 groups and 312 assertions each**, included in the totals above. Three fills reached three, seven and nine micros at 01:00 Chicago. The tests varied side, synchronous versus later delivery and equal versus staggered prices.

| Case | Passed per build | Decision |
| --- | ---: | --- |
| R92 complete | 8/8 | Three OCO pairs, 9/9 coverage, one correctly sided nine-micro FPX |
| R92 temporary gap | 8/8 | Missing OCO on the second stop blocked exit. The marker remained after restoration. |
| R97 cleanup and restart | 16/16 | One nine-micro close, six protective cancellations, confirmation, retirement and clean restart |

Gross was $90 at equal prices and $86 at staggered prices. Eight restart cases had zero fees. Eight used $0.94 per micro per side, totaling $16.92. Modeled cost was $18. Confirmed profit, modeled profit and daily P&L survived restart.

### Startup, diagnostics and scope

The [17:25](evidence_1215/1215_sr_abort_172848.txt) and [20:36](evidence_1215/1215_sr_diag_stop_204059.txt) December 15 starts do not establish the live object values at notification time. Scheduled starts remain ineligible for deferral. Both v31 and all 24 v32 startup controls reproduced. The 72 v38 cases include the first timer check, binding and service failures, manual handoff, shutdown and a missed scheduled minute. The existing 86 connection updates and seven clearances matched v37 in order after timestamp removal. See [the exact grammar audit](CHANGES.md#exact-literal-audit).

- The four FPX modes passed 16 variants each. Counts at dispatch and three later intervals were 1,1,1,1 for contradictory, outstanding and null requests and 1,2,2,2 for clean refusals.
- Both v33 controls reproduced the archived logs. With the names, seeded history and R93 fee timing adjusted, v38 showed exactly the 14 expected old quote-count differences per build. Historical v13–v32 controls matched their archives and the v13 driver retained its six expected differences per candidate build. Ordered title checks covered v14–v37. The v25 fixture replay reproduced 16 and 28 old-input differences and 6,832 and 6,870 corrected passes. See `ceiling.log`, `prior.log`, `legacy.log`, `prefixes.log` and `fixtures.log`.
- Six funded and 16 intermediate-cash probes matched their prior outcomes. Incorrectly verifying a zero fee can still retire at intermediate gross cash. Service loss before notification and fee changes during the last cached balance read can escape earlier observations. See `limits.log` and the R128 interval controls.

Offline substitutes cannot establish installed callback sequencing, Windows file sharing or provider history completeness. The overnight regressions do not qualify unrestricted multi-fill operation. R131 §§2.7–2.9 remain outside the code changes. Installed compilation, module verification, historical regressions, flat-account checks and supervised calibration remain separate. See [Recovery](RECOVERY.md).
