# FastEval50K v42 offline qualification

**656 ordinary cases passed with 2,940 assertions.** Every ordinary variant ran for types 2 and 3, both long and short. The driver uses the supplied offline service substitutes, direct managed callbacks and local durable records. It can replay getters that change state during a decision. No account was contacted.

[Harness](v42_harness.zip) · [Review mapping and literal audit](CHANGES.md) · [Historical replay](ANALYZER.md) · [Operator procedure](RECOVERY.md)

## New matrix

Each count includes all four combinations. Exact case names and individual assertion counts are in `receipts/multi.log` and `receipts/boundary.log`. A dispatch veto means no competing managed request. A retirement veto means the recovery marker remains. Some transient disagreements first wait for evidence and reach HOLD on the existing timeout.

| Suite and review | Cases | Checks | Adverse evidence and observed outcome | Clean control |
| --- | ---: | ---: | --- | --- |
| Multi42 fill, RFF2 4.2 | 72 | 220 | Incorrect object price, size, grid or ID, unproven cross-ID, changed duplicate time, amended or detached original, replacement price, duplicate or missing row and visible or vanished closing execution withheld dispatch. A replacement fee preserved supervision with HOLD. | A matched three-micro fill and a genuine duplicate callback each allowed one exit. |
| Multi42 cancel, 4.2–4.3 | 60 | 200 | PartFilled at zero or full, a report ahead of its execution, a vanished fill, mismatched exposure, adverse quote, session window, service, cash and history prevented cancellation. A false empty or late fill prevented re-entry. | Two of five filled, one cancellation, then an exit for two. Matching delayed evidence released cancellation. A genuine zero allowed another entry. |
| Multi42 pair, 4.1/4.4 | 80 | 268 | Missing stop, through-limit fill, off-grid or changed terminal terms, wrong side, duplicate or crossed groups, missing or reused IDs, missing OCO, older handles and an incorrect managed return withheld retirement, dispatch or retry. An object could not corroborate its own repair. | At-limit and improved targets retired. A repaired active leg with a distinct matching row allowed the exit. |
| Multi42 lots, 5.1–5.3 | 64 | 360 | Contradictory entry or FPX prefixes, incorrect terminal average, swapped levels, excess pairs and incorrect residual terms blocked action or settlement. Partial market allocation across distinct prices withheld a retry. Excess protective, platform and simultaneous closes retained recovery. | Separate entries of 1 and 2, or 1 and 39, one point apart. Synchronous submission, callback-proven aliases, two pairs, partial then full market execution, weighted retirement and a second reservation succeeded. Interchangeable residual units allowed one retry. A filled target left exactly two independently protected units. |
| Multi42 authority, 4.4–4.6 | 64 | 324 | Flat then open, invalid or reversing cash, split debits, a stop touched during a clock read, execution visibility during clock or quote reads, service loss, platform handoff, persistent stop touch and the manual switch prevented a competing request. A throwing fee getter preserved all three units and blocked accounting. | Normal scheduled exit, a single verified debit and independently known exposure after a fee failure remained supervised. Refusals at 29 and 31 seconds respected the interval and ceiling. |
| Multi42 account, 4.5/4.7 and R135/R137 | 84 | 336 | Prior activity at baseline, orphan or duplicate history, impossible totals or averages, missing rows, prior ID reuse, idle event/cache disagreement, late cash changes, rollover loss and incomplete or apparently complete reconnect replay withheld authorization or settlement. Superseded historical price and fee disputes retained supervision with recovery. | Empty first use, consistent weighted history and clean rollover succeeded. A funded first day with 350 room was STUCK. |
| Multi42 final, 4.5–4.6 | 48 | 304 | During replacement, fee-to-cache changes, fee amendments, extra fills, position or service changes and replacement fees retained the marker. Retired time, price, average or fee amendments blocked the next reservation. The unverified default retained recovery. | A verified three-unit target close retired at the correct balance. |
| Multi42 threads, 5.6 | 48 | 344 | Separate threads held each account collection, cash or HOLD lock, or delivered overlapping order, position, execution and cash callbacks. No competing dispatch followed an evidence gap. An overlap during the managed call left one request and no retry. | A completed callback on a second thread followed by a fresh decision permitted one request. |
| Boundary42 gate, 4.5/5.6 | 48 | 216 | Changed cache, a worker event or contention on cash, orders or executions during entry or replacement prevented the action. The lock holder was still running when the decision returned. | Entry and retirement completed with unimpeded samples. |
| Boundary42 inventory, R135/R137 2.1–2.6 | 44 | 184 | Learned Market collision, transient missing idle history, pre-callback disappearance, returning then missing cancellation, late fill, historical OCO reuse, first use with history, service loss on restart and exposure on rollover prevented a new action or clean save. | Distinct learned group and independently enriched replacement average allowed a timed exit. |
| Boundary42 settlement, 4.4/5.6 | 44 | 184 | A price valid only for the other target, conflicting sibling or ID, competing closes, late commission change, transient unexplained cash or changed closing timestamp retained recovery. | Two distinct targets, one target split into two executions and a stop-only reservation with no requested target all retired. |
| **Total** | **656** | **2,940** | | |

The harness uses verified zero or one-dollar synthetic charges for certain positive controls. They do not set live fees. Position and cash updates are independent of order reports. A contested callback can be refused under the ordinary ledger lock. No claim is made that its fill was absent. The latch and durable marker require independent reconstruction.

## Inherited suites and conflicting ordinary expectations

The original v41 inputs and expectations ran first with only candidate name selection and the hook indentation updated. All drill cases and all 360 OCO permutations passed. The original ordinary suite had **14 differences**, plus six hook cases reaching the same invalid target condition. These are real differences from v41. The literal requirement that every older ordinary assertion still pass conflicts with this round’s safeguards.

| Original case | Why v42 differs | Separate v42 fixture |
| --- | --- | --- |
| 3.5 return debit invalid baseline | The simulated target is below its limit and a NaN event cannot be erased by later valid events. | Use a two-tick target and require continued HOLD and recovery after the invalid event. |
| R87.1 earlier FPX | Two old filled rows share an ID, have no executions and appear after startup. | Use a saved record and distinct, backed historical IDs at restart. |
| R87.2 pending sibling | A CancelPending leg reverts to Working without independent terminal resolution. | Check continued veto. The ordinary lag-release control still passes. |
| R87.4 Working, Accepted, PartFilled | Four reported units have no executions, exposure or protection. | Supply one four-unit execution, the position and a matching pair before requesting cancellation. |
| R87.5 silent then proven alias | A silently changed ID lacks independent corroboration. | Supply a separate matching terminal copy. |
| R87.7 net real | A two-tick target execution was reported against an 80-tick limit. | Request the actual one- or two-tick target throughout the net-cash family. |
| fee clean | The duplicate callback helper also appended a duplicate execution row. | Redeliver only the callback. Keep the duplicate collection test in Multi42. |
| retry reset | The target was 19 points through its limit. The next reservation reused an earlier OCO. | Use a valid target fill, corresponding cash and a fresh group. |
| balance −396 | A losing long exit was labeled a profitable target. | Deliver a stop fill at the same economic price. |
| R89 operator during retirement | The through-limit target prevented arrival at the gate. | Use a valid fill and matching cash before asserting gate exclusion. |
| R89 duplicate copy confirmed and mutated original | Through-limit fills and duplicate collection rows confounded duplicate identity. A transient original mutation also matters in v42. | Use genuine callback redelivery and a valid target. Require recovery for the changed original. |
| Injected precommit ×5 and commit locks | The same through-limit fill prevented reaching the instrumentation. | Use the correct limit and cash. Confirm each injected failure and both replacement locks. |

`fixtures42.py` generates the ordinary changes only in a temporary copy. Original logs are `original-cases.log` and `original-injected.log`. The corrected runs, `candidate-cases.log` and `candidate-injected.log`, match the archived v41 PASS lines, order and totals byte for byte. The checks on the corrected cases include the different veto expectations above.

| Suite | Groups | Assertions | Result |
| --- | ---: | ---: | --- |
| Callback suite with corrected ordinary fixtures | 10,741 | 93,277 | PASS |
| Instrumented suite with corrected ordinary fixtures | 10,779 | 93,444 | PASS |
| Startup | 72 | 566 | PASS, 93 diagnostics passed grammar |
| R122 | 472 | 4,648 | PASS |
| R124 | 762 | 7,164 | PASS |
| R126 | 702 | 5,743 | PASS |
| R128 | 922 | 7,773 | PASS |
| R130 | 1,143 | 7,670 | PASS |
| R131 | 886 | 6,494 | PASS |
| R133 | 782 | 6,600 | PASS |
| R135 | 908 | 8,542 | PASS |
| R137 | 700 | 6,078 | PASS |
| Supplemental R102–R111 | 159 | 1,554 | PASS |

R122 through R137 counts are per build. Each normal and instrumented result was compared with its archived v41 result. The two full callback logs retain the 32 overnight 3 + 4 + 2 groups and 312 checks. The separate delivery and gross-cash controls reproduce the known limitations.

## Wednesday calibration

R140 describes 195 additional cases without supplying the independent executable test matrix. `Evening42.cs` reconstructs it. V41 and v42 each passed **195 groups and 2,921 assertions** with byte-identical result logs. The supplied v41 Wednesday fixtures in the review suites also passed.

Three complete handoffs start on December 16, roll to December 17, verify the 17-key record, exercise the manual gate, stop, restart and complete stop, improved-target and timed exits. The other 192 cases combine two directions, synchronous or later reporting, both protective report orders, two debit timings, four historical representations and three exits. The delayed group fills 12 seconds later and verifies a ten-minute deadline from the accepted time. There are 48 mixed-average cases and 16 timed exits after historical replacement.

The starting simulated inventory is nine orders and five executions at 50,565.08. A one-micro drill at 18:30 Chicago uses 40/80 ticks with both verification settings −1. All completed unverified scenarios retain the recovery marker through shutdown. This is an offline test of behavior. Provider replay, Windows lock semantics, fee posting and delivery races remain installation checks.
