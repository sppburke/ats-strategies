# FastEval50K v36 offline scenarios

**Both v36 builds passed all 922 R128 groups and 7,773 assertions each.** The ordinary and instrumented result logs match byte for byte. Running the same tests on [untouched v35](FastEval50K_v35_original.cs) reproduced 602 adverse results. The remaining 320 shared passes include the known sampling limits in §2.8. All inherited v35 suites passed their expected outcomes.

[Source](FastEval50K.cs) · [R128](R128_thirty-second_review.md) · [Changes](CHANGES.md) · [Historical comparisons](ANALYZER.md) · [Recovery](RECOVERY.md) · [Harness](v36_harness.zip)

## R128 decisions

`R128.cs` uses the maintained offline services and the review's event sequences. `matrix128.py` checks every title in order, the specific first failed assertion for each adverse v35 case and equality of the two v36 logs. The instrumented build uses the inherited gate and replacement hooks in a scratch source copy. The counts include additional tests of individual callback fields and clean controls. See `receipts/r128.log`, `v35-r128.log`, `v36-r128.log` and `hooked-r128.log`.

| Section | v35 adverse | Shared passes | v36 passed per build | v36 assertions per build |
| --- | ---: | ---: | ---: | ---: |
| §2.1 Idle cash | 58 | 17 | 75 | 559 |
| §2.2 A Idle history | 52 | 17 | 69 | 418 |
| §2.2 B Reservation snapshot | 64 | 16 | 80 | 624 |
| §2.3 Detached FPX | 96 | 32 | 128 | 1,696 |
| §2.4 Reports after retirement | 128 | 16 | 144 | 864 |
| §2.5 Entry authorization | 80 | 16 | 96 | 656 |
| §2.6 Post-close position | 64 | 48 | 112 | 1,304 |
| §2.7 Historical commission | 32 | 24 | 56 | 520 |
| §2.8 Sampling intervals | 0 | 128 | 128 | 928 |
| §3.3 Funded v10 | 28 | 6 | 34 | 204 |
| **Total** | **602** | **320** | **922** | **7,773** |

The scheduled fixture uses the December 16, 2026 18:30 Chicago bar for trading date December 17. It starts flat with nine terminal orders, five executions and $50,565.08. Each reservation is one micro with a 40-tick stop, 80-tick target and ten-minute hold. Groups of 16 vary direction, entry callback timing, entry visibility or protective reporting order, and calibration versus verified fees. Verified-only groups have eight variants. Calibration sets both fees to −1. The verified test fixture assumes zero reported execution commissions, a $0.94 entry debit and $1.88 round turn.

### §2.1 and §2.2 A · Between audits

- A $50,564.14 or NaN USD CashValue event followed by $50,565.08 left the cache at $50,565.08. Both empty-schedule runs showed HOLD on subsequent heartbeats. Each sequence prevented 16 scheduled entries. Two matching events remained eligible. A debit and return during the last pre-reservation Simulation check withheld 16 entries with the marker installed. In eight verified cases the strategy accepted its own settled fills and then caught a new discrepancy and return to settled cash.
- A blank or duplicate execution ID or order ID stopped validation before subscription. The clean seed passed two audits. An execution alone, a Filled order with its execution, or a new cumulative fill on the cancelled manual order each prevented 16 entries before any setup or marker write. Unchanged history allowed submission and retirement. Initial inventory still requires independent reconciliation.

### §2.2 B · During setup

An execution alone or a terminal Filled order alone appeared inside SetStopLoss and, separately, SetProfitTarget. Across 64 cases the drill kept the nine-order, five-execution snapshot, withheld submission and retained the marker. All 16 clean controls entered and retired after Cancelled 0. The source check separately verifies the drill snapshot occurs before SaveState and the ordinary entry snapshot remains after setup.

### §2.3 · Detached refusal

Two managed FPX callbacks established the same ID. The newer reference acknowledged Cancelled 0. While the older reference was absent from the account rows, a position callback observed a missing ID, changed ID, Limit type, quantity two, Rejected state or Filled 1. Returning that reference to its original terms and using it as the account row failed to release a retry after 31 seconds in every disputed case. Filled 1 already blocked v35.

An independent Cancelled 0 account row released a single retry in the missing and changed ID cases. The same protection and release held when a distinct managed return later became a callback reference. Clean detached controls retried once. The inherited R98 independent-return tests also passed.

### §2.4 · Late terminal reports

After clean Cancelled 0 retirement, a Filled 1 replay on the managed entry triggered immediate ownership loss and HOLD in all 16 variants. The harness checked before delivering any execution, position change or new idle audit. Isolated filled quantity, Filled state and nonzero average on either callback arguments or the object, and a fill identified by signal alone, produced the same outcome. The cleared file remained unchanged. A repeated Cancelled 0 and a consistent fill replay after genuine verified retirement remained unheld.

### §2.5 · Final entry check

During the tenth active-reservation cash read, changing DrillOnly to false, Funded to true, BacktestChain to true, State to Historical or MaxMicros to two withheld all 16 entries per change. Each retained its marker and reported the authorization change. Fixed settings permitted one entry and clean zero-fill retirement per control.

### §2.6 · Opposite exposure

After one timed FPX and two terminal protective cancellations, cash was outstanding. A separate opposite-side position callback, opposite position views followed by flat, an opposite argument alone and an opposite object alone each caused immediate ownership loss. All 32 verified cases retained their markers after matching cash. All 32 calibration cases retained their markers and also recorded the ownership fault. Flat and original-side lag controls followed normal settlement, including the expected unverified calibration HOLD.

### §2.7 · Final historical fee

The third service inspection during installation changed a historical commission from zero to $0.25 on the original execution or on a same-ID replacement. Each case ran after a filled close and after a verified zero-fill cancellation. All 32 kept the original marker byte for byte and withheld confirmation. The 24 unchanged and matching replacement controls retired. The selected original historical commission was read twice during installation. R126's current-fee controls retained six reads with history and four without.

### §2.8 · Remaining sampling intervals

These tests deliberately reproduce the review's remaining limits. When the price service changed during the final cached cash getter, the following actions occurred in both versions.

| Action | Service changed without callback | Loss callback delivered during getter |
| --- | ---: | ---: |
| Entry | 16/16 | 0/16 |
| Entry cancellation | 16/16 | 0/16 |
| Timed FPX | 16/16 | 0/16 |
| Verified retirement | 8/8 | 0/8 |

A fee amendment during that final getter still allowed eight verified retirements for current fees and eight for historical fees. The samples are independent. A later notification cannot recall an earlier action. No extra sampling loop was added.

### §3.3 · Historical simulation

In both directions all 15 disputed zero-fill variants withheld the simulated $500 payment. Both clean variants paid it. V35 had already withheld the persistent FPX contradiction. The 28 further disputed payments reproduced on v35 were withheld by v36. See [the funded cases and unchanged §3.4 control](ANALYZER.md#funded-alias-cases).

## Inherited v35 regressions

| Exercise | Groups | Assertions | Result |
| --- | ---: | ---: | --- |
| Ordinary callbacks | 10,741 | 93,277 | Exact v35 log, 360 permutations |
| Instrumented callbacks | 10,779 | 93,444 | Exact v35 log, 360 permutations |
| R122, each build | 472 | 4,648 | Exact v35 log |
| R124, each build | 762 | 7,164 | Exact v35 log |
| R126, each build | 702 | 5,743 | Exact v35 log |
| Startup | 72 | 566 | All titles and checks preserved |
| Seven supplemental suites | 159 | 1,554 | All titles and checks preserved |
| Historical delivery, each build | 4 | 16 | Single and duplicate observations reproduced |

The R122, R124 and R126 controls reproduced the expected 288, 490 and 493 respective differences on v32, v33 and v34. The R124 count includes 48 absent seventh samples. R126 retained the separate FastPass50K folder control. R124's ten Wednesday exercises covered rollover, handoff, shutdown, restart and dispatch. Filled calibration retained the marker with `commission unverified`. The seven supplements cover R102–R106, R108 and R111. See [v35 case descriptions](v35_SCENARIOS.md), `verify.log`, `control.log`, `review.log`, `r126.log` and `supplement.log`.

### Overnight 3 + 4 + 2

Both callback builds passed **32 groups and 312 assertions each**, included in the callback totals. Three fills reached three, seven and nine micros at 01:00 Chicago. The tests varied direction, synchronous versus later delivery and equal versus staggered prices.

| Case | Passed per build | Decision |
| --- | ---: | --- |
| R92 complete | 8/8 | Three OCO pairs, 9/9 coverage, one correctly sided nine-micro FPX |
| R92 temporary gap | 8/8 | Missing OCO on the second stop blocked the exit. The marker remained after restoration. |
| R97 cleanup and restart | 16/16 | One nine-micro close, six protective cancellations, confirmation, retirement and clean restart |

Gross was $90 at equal prices and $86 at staggered prices. Eight restart cases had zero fees. Eight used $0.94 per micro per side, totaling $16.92. Modeled cost was $18. Reconciled and modeled results and daily P&L survived restart.

### Startup and log checks

The [17:25](evidence_1215/1215_sr_abort_172848.txt) and [20:36](evidence_1215/1215_sr_diag_stop_204059.txt) starts on December 15 recorded Connecting / Connecting after startup. Live object values at notification time remain unknown. Both v31 controls and all 24 v32 controls reproduced. V36 retained the 24 updated cases and 48 R122 cases, including binding changes, getter failures, stale dispatch, shutdown, manual handoff and a missed scheduled minute. Only a qualifying empty-schedule drill can defer the exact pair before the first timer check. Scheduled starts remain ineligible.

The [unchanged grammar](evidence_1215/log_grammar.py) accepted the identifier, three new reasons, six rendered fault forms, existing cash and fee messages, 86 connection updates and seven clearances. Connection bodies matched v35 in order. The R104 checks confirm the live identifier immediately precedes startup. See [literal audit](CHANGES.md#exact-literal-audit), `startup.log`, `connection-notes.log`, `*-idle.log` and `*-faults128.log`.

### Additional controls and scope

- The four FPX modes each passed 16 variants. Counts at dispatch and three later intervals were 1,1,1,1 for contradictory, outstanding and null requests and 1,2,2,2 for clean refusals. See `ceiling.log`.
- The v33 drivers reproduced both archived logs. Adapting the class and namespace for v36 retained 14 expected older quote-count differences per build. Historical v13–v32 controls matched their archives, with the six expected v13 delayed-completion differences per candidate build. Title checks covered v14–v35. The v25 fixture replay reproduced 16 and 28 old-input differences and 6,832 and 6,870 corrected passes. See `prior.log`, `legacy.log`, `prefixes.log` and `fixtures.log`.
- The six funded probes and 16 intermediate-cash probes matched the prior results. Incorrectly verifying a zero fee still permits four premature retirements at intermediate gross cash. All nine synthetic CSVs matched v35. See `limits.log` and [Analyzer](ANALYZER.md).

Offline substitutes cannot establish installed callback order, file sharing on Windows or provider history completeness. R128 §2.9 keeps concurrent callbacks, collection contention, partial fills, multiple protective pairs and competing executions outside this qualification. Installed compilation, module identity, historical comparisons, flat-account checks and supervised calibration remain separate. See [Recovery](RECOVERY.md).
