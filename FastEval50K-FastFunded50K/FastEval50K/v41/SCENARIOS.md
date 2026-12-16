# FastEval50K v41 offline scenarios

**Both v41 builds passed 700 R137 groups and 6,078 assertions each.** Ordinary and instrumented R137 logs matched byte for byte. The untouched v40 reproduced all 456 expected differences and shared 244 passes. The two full callback suites also retained their exact v40 results.

[R137](R137_thirty-seventh_review.md) · [Changes and literal audit](CHANGES.md) · [Historical replay](ANALYZER.md) · [Recovery](RECOVERY.md) · [Harness and receipts](v41_harness.zip)

## R137 results

Counts are per build. The harness implements the published cases and controls, including fresh starts, intact originals, settled history that remains visible and the active original-fee check. These are independently constructed variants. The review describes 550 variants plus 96 restart and rollover cases and supplies no executable matrix. The maintained tests here comprise the 96 restart and rollover cases, 584 other simulated live cases and 20 funded cases.

| Section | v40 differences | Shared passes | v41 passes | v41 checks |
| --- | ---: | ---: | ---: | ---: |
| §2.1 Restart and rollover | 64 | 32 | 96 | 720 |
| §2.1 Fresh folder | 32 | 16 | 48 | 240 |
| §2.2 Initial groups and quantities | 32 | 48 | 80 | 304 |
| §2.3 Initial averages | 32 | 0 | 32 | 128 |
| §2.3 Protected trade | 96 | 64 | 160 | 1,856 |
| §2.4 Idle position update | 48 | 16 | 64 | 320 |
| §2.4 Returning retired inventory | 16 | 16 | 32 | 336 |
| §2.5 Initial price and intact original | 32 | 32 | 64 | 512 |
| §2.5 Verified initial commission | 16 | 0 | 16 | 128 |
| §2.5 Retired original | 40 | 16 | 56 | 984 |
| §2.6 Independent retired averages | 32 | 0 | 32 | 448 |
| §3.3 Funded v10 settlement | 16 | 4 | 20 | 102 |
| **Total** | **456** | **244** | **700** | **6,078** |

The archive contains `R137.cs`, `r137.sh` and `matrix137.py`. The verifier checks every title in order and the first divergent assertion on v40. See `receipts/r137.log`, `v40-r137.log`, `v41-r137.log` and `hooked-r137.log`. A FAIL in a historical negative control records a specific reproduced difference.

The evening fixture runs December 16, 2026 Chicago time for trading date December 17. The starting view has cash 50,565.08, nine orders and five executions. The earlier entry is 3 at 26435.00, 4 at 26435.25 and 2 at 26435.50. Its exits are 1 at 26468.00 and 8 at 26467.50. Three cancelled pairs and a zero-fill manual cancellation complete the inventory. The current reservation uses one micro with one protective pair.

Sixteen-way cases vary direction, synchronous or later reporting, a scenario-specific choice and fee settings. The choice covers an empty or scheduled start, protective report order or which independent execution carries the changed view. Some cases test a veto before those later choices can take effect. Eight-way cases use verified fees. Scheduled bars are 18:30 and, for a second reservation, 19:00. Verified cases model 1.88 per round turn and a 0.94 entry debit. Both fee inputs are −1 for calibration.

### §2.1 Reconciliation

The cash read changed the position views to nonflat or the price service to Connecting. Each change persisted through reconciliation and was restored before the next ordinary audit.

| Starting point | Nonflat | Connecting | Clean |
| --- | --- | --- | --- |
| Restart with an earlier date | 16 prior records preserved | 16 preserved | 16 advanced |
| First bar of the new trading date | 16 prior records preserved | 16 preserved | 16 advanced |
| Fresh folder | 16 first writes withheld | 16 withheld | 16 saved |

V40 saved every disputed view and entered in each scheduled variant after restoration. V41 issued no authored request in those 96 disputed cases. Among the 48 clean cases only the 24 scheduled ones entered. The repeat samples still leave a timing interval after the final read.

### §2.2 Initial inventory

- The historical Market entry row had no OCO. Its independent attachment supplied the same group as the attachment-only Market exit. All 16 collisions failed initial qualification in v41. V40 entered in all 16. Both builds entered in all 16 distinct-group controls.
- With the four-micro entry execution removed and the one-micro exit detached, v41 refused all 16 saves. V40 saved all 16, then refused entry. Keeping every fill but detaching the one-micro exit permitted 16 flat saves. The unresolved link still blocked authorization with the marker installed.
- Both builds allowed 16 internally consistent eight-micro exit histories against nine entered. A fill missing from both sources can escape detection. The independent nine-in, nine-out inventory remains essential.

### §2.3 Historical averages and enrichment

All 16 initial orders with a separately rounded attachment average and all 16 with a correct supplied order average and a zero attachment average entered in v41. V40 refused all 32. The weighted entry price was approximately 26435.22222222222. The rounded copy reported 26435.222222222.

| Evidence while protected | v40 timed exits | v41 timed exits |
| --- | ---: | ---: |
| Independent copy gains a proven average from zero | 16/16 | 16/16 |
| Independent copy rounds an existing proven average | 0/16 | 16/16 |
| Independent copy receives the first OCO | 0/16 | 16/16 |
| Both gain a consistent OCO, only the copy gains the average | 0/16 | 16/16 |
| Original reattaches, copy gains OCO | 0/16 | 16/16 |
| Original reattaches, copy gains average | 0/16 | 16/16 |
| Original reattaches, only the original gains average | 0/16 | 16/16 |
| Incorrect average | 0/16 | 0/16 |
| Group collides with current protection | 0/16 | 0/16 |
| Incorrect average after reattachment | 0/16 | 0/16 |

Of the 112 clean v41 exits, all 56 verified cases retired at −1.88. All 56 unverified cases preserved the marker and produced the commission fault. The 48 adverse cases retained their markers. The inherited R111 supplemental tests also preserve the veto on an independent replacement supplying the sole link while the retained original remains detached.

### §2.4 Idle position updates

During a flat update, the manual cancellation disappeared, a historical execution disappeared, or an unrelated Working order appeared. The harness restored the previous collection before the scheduled bar. V41 blocked all 48 entries and preserved the prior record. The 16 unchanged controls entered.

An earlier callback-only cancellation or verified execution first became visible at an idle position update. If the row then vanished, all 16 second submissions were blocked. If it remained, all 16 proceeded. V40 submitted in all 64 disputed cases across both sets. A busy collection can also cause a conservative HOLD under the new nonblocking check. Provider contention frequency remains unmeasured.

### §2.5 Original executions behind matching replacements

Every mutation below affected the superseded original. The visible replacement retained its ID, price, quantity and attachment terms.

| Evidence | v41 result |
| --- | --- |
| Initial price amended while idle | 16 entries blocked, 16 intact controls entered |
| Initial price amended during the first trade | 16 timed exits, 16 markers retained with history fault |
| Intact initial original during the first trade | 16 exits, eight verified retirements and eight calibration markers |
| Initial commission amended with verified fees | Eight idle entries blocked. Eight active trades exited and retained their markers. |
| Retired original price amended during second setup | Eight second submissions blocked with marker. Eight intact controls submitted. |
| Prior price changed during the second trade | Eight second timed exits, zero second retirements |
| Prior execution ID changed | Eight second timed exits, zero second retirements |
| Prior attachment quantity changed | Eight second timed exits, zero second retirements |
| Prior attachment detached | Eight second timed exits, zero second retirements |
| Prior original intact | Eight second timed exits and eight successful second retirements |

The 32 amended retired originals preserved the second marker, HOLD and the first confirmed result of −1.88. The intact second trades confirmed −3.76. V40 retired all 32 disputed second trades. The active checks distinguish the dispute in older history from evidence about current exposure.

### §2.6 Ordinary observations

The original managed entry and execution carried the correct price of 20,000. A separate account row, an independent replacement execution or a matching idle duplicate carried a zero object average. V41 allowed all 24 second entries. When the duplicate arrived during the second trade, all eight second timed exits dispatched and retired. V40 blocked all 24 entries and all eight exits. R135's incorrect-average and changed-time controls remained in force.

### §3.3 Funded historical simulation

Both builds withheld 16 disputed payments and completed the four clean controls. The long and short cases exercised transient Working averages, supplied callback averages including NaN, temporary OCOs, a Market type before the first positive limit, the original Market target with no limit and an off-grid execution. [Analyzer results](ANALYZER.md#r137-33-simulated-settlement) give the balance, payment and file checks.

## Inherited v40 regressions

| Exercise | Groups | Assertions | Result |
| --- | ---: | ---: | --- |
| Ordinary callbacks | 10,741 | 93,277 | Exact v40 log, 360 permutations |
| Instrumented callbacks | 10,779 | 93,444 | Exact v40 log, 360 permutations |
| R122, each build | 472 | 4,648 | Exact v40 log |
| R124, each build | 762 | 7,164 | Exact v40 log |
| R126, each build | 702 | 5,743 | Exact v40 log |
| R128, each build | 922 | 7,773 | Exact v40 log |
| R130, each build | 1,143 | 7,670 | Exact v40 log |
| R131, each build | 886 | 6,494 | Exact v40 log |
| R133, each build | 782 | 6,600 | Exact v40 log |
| R135, each build | 908 | 8,542 | Exact v40 log |
| Startup | 72 | 566 | All titles and checks preserved |
| Seven supplemental suites | 159 | 1,554 | Includes R111's 46 groups and 364 checks |
| Historical delivery, each build | 4 | 16 | Single and duplicate outcomes preserved |

The v32 through v39 strategy controls reproduced 288, 490, 493, 602, 840, 612, 492 and 606 expected differences respectively. R124 includes 48 absent seventh samples. The R128 sampling limitations remain observable. See [v40 scenarios](v40_SCENARIOS.md), `verify.log`, `control.log`, `review.log`, `r126.log` through `r135.log`, `startup.log`, `supplement.log` and `delivery.log`.

### Overnight 3 + 4 + 2

Both callback builds passed **32 groups and 312 assertions each** within the totals above. At 01:00 Chicago, cumulative entry fills reached three, seven and nine. The tests varied side, synchronous versus later delivery and equal versus staggered prices.

| Case | Passed per build | Decision |
| --- | ---: | --- |
| R92 complete | 8/8 | Three OCO pairs, 9/9 coverage, one correctly sided nine-micro FPX |
| R92 temporary gap | 8/8 | Missing OCO on the second stop blocked the exit even after restoration. The marker remained. |
| R97 cleanup and restart | 16/16 | One nine-micro close, six protective cancellations, confirmation, retirement and clean restart |

Gross was $90 at equal prices and $86 at staggered prices. Eight restart cases charged zero and eight charged $0.94 per side per micro, totaling $16.92. Modeled cost was $18. Confirmed profit, modeled profit and daily P&L survived restart. These results cover the original overnight sequence. General multi-fill qualification remains separate.

### Startup and compatibility

The [17:25](evidence_1215/1215_sr_abort_172848.txt) and [20:36](evidence_1215/1215_sr_diag_stop_204059.txt) records do not establish the live service readings at notification time. Scheduled starts remain ineligible for deferral. Two v31 and 24 v32 startup controls reproduced. The v41 suite checked first timer behavior, binding, service failures, manual handoff, shutdown and missed scheduled time. The 86 updates and seven clearances matched v40 in order after removing timestamps. The supplied grammar also accepted the actual v41 identifiers. See the [literal audit](CHANGES.md#exact-literal-audit).

- Four FPX modes passed 16 variants each. Counts at dispatch and three later intervals stayed 1,1,1,1 for contradictory, outstanding and null requests and 1,2,2,2 for clean refusals.
- Both v33 controls reproduced their complete logs. The old quote counts gave exactly 14 expected differences per candidate build. Ordered title comparisons covered v14–v40. Historical v13–v32 controls matched all 20 archives. The v13 compatibility driver retained its six expected differences per candidate build. The v25 fixture replay reproduced 16 and 28 original-input differences and 6,832 and 6,870 corrected passes. See `prior.log`, `prefixes.log`, `ceiling.log`, `legacy.log` and `fixtures.log`.
- The six funded and 16 intermediate-cash probes retained their outcomes. In particular, a synchronous simulated exit execution before managed-return binding remains a conservative refusal. Incorrectly verified zero fees can still produce retirement at intermediate gross cash.

No installed session was exercised. Offline tests cannot establish actual provider completeness, notification timing, concurrent delivery or Windows file sharing. The service sampling interval, stop-touch latch and competitive closing risks in R137 §§2.7–2.9 remain. Installed build verification, historical comparisons, supervised flat checks, calibration, stopped reconciliation and independent cost verification are separate steps in [Recovery](RECOVERY.md).
