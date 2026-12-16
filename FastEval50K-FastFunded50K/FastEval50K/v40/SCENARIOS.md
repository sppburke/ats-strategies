# FastEval50K v40 offline scenarios

**Both v40 builds passed all 908 new groups and 8,542 assertions each.** The ordinary and instrumented logs match byte for byte. The unchanged v39 strategy passed 302 groups and reproduced 606 expected differences. All inherited callback cases and assertion counts are preserved.

[R135](R135_thirty-sixth_review.md) · [Changes and literal audit](CHANGES.md) · [Analyzer](ANALYZER.md) · [Recovery](RECOVERY.md) · [Harness](v40_harness.zip)

## R135 results

The harness runs `R135.cs` against the v39 compiler input, the ordinary v40 source and a scratch copy with the inherited gate and file-replacement hooks. `matrix135.py` checks the ordered titles, every result, the first failed assertion in each v39 difference and the totals. Shared passes include both clean controls and existing vetoes. The 880 simulated live groups cover §§2.1–2.6. The 28 historical groups cover the 18 §3.3 review cases plus ten checks on the remaining alias comparisons in that snippet. See `receipts/r135.log`, `v39-r135.log`, `v40-r135.log` and `hooked-r135.log`.

| Section | v39 differences | Shared passes | v40 passes per build | Assertions per build |
| --- | ---: | ---: | ---: | ---: |
| §2.1 Restart and rollover | 48 | 48 | 96 | 736 |
| §2.2 Initial totals and identity | 176 | 16 | 192 | 576 |
| §2.2 R97 attachment | 16 | 16 | 32 | 96 |
| §2.3 Historical enrichment and links | 96 | 64 | 160 | 1,680 |
| §2.3 C Representation transfer | 8 | 0 | 8 | 96 |
| §2.4 Absent identifiers | 96 | 32 | 128 | 1,376 |
| §2.4 Retired duplicate | 16 | 0 | 16 | 232 |
| §2.5 A Preliminary execution | 16 | 8 | 24 | 384 |
| §2.5 B Callback-only order | 16 | 32 | 48 | 448 |
| §2.6 Idle and reservation | 64 | 48 | 112 | 1,616 |
| §2.6 Second trade | 32 | 32 | 64 | 1,168 |
| §3.3 Review cases | 14 | 4 | 18 | 84 |
| §3.3 Additional alias checks | 8 | 2 | 10 | 50 |
| **Total** | **606** | **302** | **908** | **8,542** |

The Wednesday fixture uses December 16, 2026 at 18:30 Chicago, trading date December 17, with 19:00 as the second slot. The baseline has nine terminal orders, five executions, a zero-fill manual cancellation and cash of $50,565.08. It includes three entry fills of 3, 4 and 2 and two exits of 1 and 8. The 16-way tests cross long and short, synchronous and later entry reports, a scenario-specific variant and unverified versus verified costs. The variant selects a schedule, separate attachment, protective leg, report order or collection view. The eight-way retirement cases use verified costs. The simulated $1.88 round turn and $0.94 entry debit are fixture inputs. They do not establish single-micro postings on the installation.

### §2.1 Existing records

The cash getter removed the manual cancellation during reconciliation. The harness restored it before the next successful audit and tried the scheduled bar. V39 advanced the saved date in 16/16 restarts from an older record and 16/16 rollovers, then entered in all eight scheduled variants of each. V40 withheld all 32 advances, preserved the prior file and blocked subsequent submission. Sixteen additional same-date restarts exercised the `run == null` condition independently. The already-current date stayed on disk, the dispute caused HOLD and no entry followed. The 48 clean counterparts reconciled and only the scheduled ones entered.

### §2.2 Initial inventory

For each row below, both shared and independent historical attachments were exercised. V39 allowed the scheduled entry in all 16 variants of each. V40 withheld the initial record and made no submission for every dispute.

| Evidence | v40 decisions per build |
| --- | ---: |
| 3 + 4 + 3 against Filled 9 | 16 refusals |
| 3 + 3 + 2 against Filled 9 | 16 refusals |
| Missing four-micro execution | 16 refusals |
| Quantity 8, filled 9 | 16 refusals |
| Quantity 9, filled 10 | 16 refusals |
| Filled 8 against quantity 9 | 16 refusals |
| No separate order row, attachment Working | 16 refusals |
| MNQ execution one cent off grid | 16 refusals |
| Nonzero weighted average off by a tick | 16 refusals |
| Historical Market order shares a protective OCO | 16 refusals |
| Manual Cancelled 1 of 1 without an execution | 16 refusals |
| Correct weighted average and unchanged protective groups | 16 entries |

The R97 helper now sets Filled and cumulative quantity one immediately before adding its historical execution. This is the two-line fixture correction prescribed for the 48 R97/R99 delayed and reused-ID tests. Removal, timing, reuse and assertions remain unchanged. Separate tests restore the old Working 0 attachment in 16 cases and confirm refusal. The 16 terminal-one controls enter. The inherited R133 never-attached case still allows flat observation and blocks scheduled authorization after marking.

### §2.3 Historical enrichment during a protected trade

| Evidence | v39 timed exits | v40 timed exits per build |
| --- | ---: | ---: |
| Independent attachment gets first OCO | 16 | 16 |
| Shared order gets first OCO | 0 | 16 |
| Order row catches up with learned OCO | 0 | 16 |
| Correct weighted average on separate order row | 0 | 16 |
| Correct weighted average on attachment | 0 | 16 |
| Correct weighted average on shared object | 0 | 16 |
| Matching copy after genuine original reattachment | 0 | 16 |
| Wrong weighted average | 0 | 0 |
| Historical OCO collides with current protection | 0 | 0 |
| Original attached at reservation loses its link | 0 | 0 |

Clean cases also exercised closing and accounting. Verified trades retired. Unverified trades retained the marker with the commission fault. In the eight transfer cases, all three historical entry links were absent at reservation. They returned on the originals and the separate order row disappeared. Both versions exited. V39 retained all eight markers after closing. V40 retired all eight against verified cash. The R111 veto on a replacement supplying the only link still passed.

### §2.4 Absent optional values

An otherwise identical current duplicate changed only its absent OCO from empty to null. Five separate absent-signal cases changed the historical shared row, historical independent attachment, current entry, current execution copy or current duplicate. Each case went from 0/16 timed exits on v39 to 16/16 on v40. A different nonempty OCO or signal caused ownership loss and blocked all 32 exits. On retired duplicates, null-to-empty and empty-to-null OCO changes each permitted all eight next entries.

### §2.5 Collection visibility

- **Preliminary executions.** A position callback saw a fill before strategy delivery. The row vanished and the genuine callback arrived. All eight verified first trades retired without immediate HOLD. V39 submitted again in all eight. V40 blocked the second submission with its new marker installed. Restoring the execution before the next bar allowed all eight entries. A separate eight restored it only at the reservation snapshot. V40 retained those IDs, and removing the row again prevented clearance. The inherited R96 vanished controls still pass.
- **Callback-only orders.** The first Cancelled 0 order had no collection row. During a second reservation it appeared only at position callback capture, then disappeared before closing inspection. V39 cleared the second marker in 16/16 cases. V40 kept all 16 markers. The 16 cases in which the row remained visible and the 16 in which it never appeared retired normally.

### §2.6 Retirement evidence

Each stimulus below ran in eight verified variants. A second protected trade used a distinct OCO and continued the FPX sequence.

| Evidence | v40 outcome per build |
| --- | --- |
| Correct single-fill average on the separate account row, duplicate terminal object or callback argument alone while idle | 24 second entries. V39 allowed zero. |
| Incorrect average at those three locations | 24 refusals |
| Amended retained price, changed attachment quantity or detached original behind a matching visible replacement | 24 second entries blocked. V39 allowed all 24. |
| Unchanged original behind matching replacement | 8 second entries |
| Original detached only at the authorization snapshot | 8 blocks after marking. The 8 intact controls entered. |
| Duplicate one hour earlier while idle | 8 next entries blocked. All 8 same-time controls entered. |
| Correct average on frozen execution, account row or duplicate callback during the second trade | 24 second timed exits with subsequent retirement. V39 allowed zero. |
| Incorrect average during the second trade at the same locations | 24 second exits blocked |
| Duplicate one hour earlier during the second trade | 8 second timed exits blocked. All 8 same-time controls exited. |

V39 accepted the altered times both before and during the second reservation. V40 logged the existing conflicting-ID fault and lost ownership in each changed-time case.

### §3.3 Funded historical settlement

Both directions withheld the simulated $500 payment on each of seven disputes. The clean target and matching late limit completed in each direction. Additional temporary alias name, instrument, OCO and nonfinite-average disputes were withheld in both directions. Two unchanged OCO controls completed. [Analyzer results](ANALYZER.md#r135-33-funded-simulation) detail the boundary, payout files, strict failure and historical comparisons.

## Inherited v39 regressions

| Exercise | Groups | Assertions | Result |
| --- | ---: | ---: | --- |
| Ordinary callbacks | 10,741 | 93,277 | Exact v39 log, 360 permutations |
| Instrumented callbacks | 10,779 | 93,444 | Exact v39 log, 360 permutations |
| R122, each build | 472 | 4,648 | Exact v39 log |
| R124, each build | 762 | 7,164 | Exact v39 log |
| R126, each build | 702 | 5,743 | Exact v39 log |
| R128, each build | 922 | 7,773 | Exact v39 log |
| R130, each build | 1,143 | 7,670 | Exact v39 log |
| R131, each build | 886 | 6,494 | Exact v39 log |
| R133, each build | 782 | 6,600 | Exact v39 log |
| Startup | 72 | 566 | All titles and checks preserved |
| Seven supplemental suites | 159 | 1,554 | Includes R111's 46 groups and 364 checks |
| Historical delivery, each build | 4 | 16 | Single and duplicate outcomes preserved |

The v32 through v38 strategy controls reproduced 288, 490, 493, 602, 840, 612 and 492 expected differences respectively. R124 includes 48 absent seventh samples. The R128 sampling limitations remain observable. See [v39 scenarios](v39_SCENARIOS.md), `verify.log`, `control.log`, `review.log`, `r126.log` through `r133.log`, `startup.log`, `supplement.log` and `delivery.log`.

### Overnight 3 + 4 + 2

Both callback builds passed **32 groups and 312 assertions each** within the totals above. At 01:00 Chicago, cumulative entry fills reached three, seven and nine. The tests varied side, synchronous versus later delivery and equal versus staggered prices.

| Case | Passed per build | Decision |
| --- | ---: | --- |
| R92 complete | 8/8 | Three OCO pairs, 9/9 coverage, one correctly sided nine-micro FPX |
| R92 temporary gap | 8/8 | Missing OCO on the second stop blocked the exit even after restoration. The marker remained. |
| R97 cleanup and restart | 16/16 | One nine-micro close, six protective cancellations, confirmation, retirement and clean restart |

Gross was $90 at equal prices and $86 at staggered prices. Eight restart cases charged zero and eight charged $0.94 per side per micro, totaling $16.92. Modeled cost was $18. Confirmed profit, modeled profit and daily P&L survived restart. These results cover the original overnight sequence. General multi-fill qualification remains separate.

### Startup and compatibility

The [17:25](evidence_1215/1215_sr_abort_172848.txt) and [20:36](evidence_1215/1215_sr_diag_stop_204059.txt) records do not establish the live service readings at notification time. Scheduled starts remain ineligible for deferral. Two v31 and 24 v32 startup controls reproduced. The v40 suite checked first timer behavior, binding, service failures, manual handoff, shutdown and missed scheduled time. The 86 updates and seven clearances matched v39 in order after removing timestamps. The supplied grammar also accepted the actual v40 identifiers. See the [literal audit](CHANGES.md#exact-literal-audit).

- Four FPX modes passed 16 variants each. Counts at dispatch and three later intervals stayed 1,1,1,1 for contradictory, outstanding and null requests and 1,2,2,2 for clean refusals.
- Both v33 controls reproduced their complete logs. The old quote counts gave exactly 14 expected differences per candidate build. Ordered title comparisons covered v14–v39. Historical v13–v32 controls matched all 20 archives. The v13 compatibility driver retained its six expected differences per candidate build. The v25 fixture replay reproduced 16 and 28 original-input differences and 6,832 and 6,870 corrected passes. See `prior.log`, `prefixes.log`, `ceiling.log`, `legacy.log` and `fixtures.log`.
- The six funded and 16 intermediate-cash probes retained their outcomes. In particular, a synchronous simulated exit execution before managed-return binding remains a conservative refusal. Incorrectly verified zero fees can still produce retirement at intermediate gross cash.

No installed session was exercised. Offline tests cannot establish actual provider completeness, notification timing, concurrent delivery or Windows file sharing. The service sampling interval, stop-touch latch and competitive closing risks in R135 §§2.7–2.9 remain. Installed build verification, historical comparisons, supervised flat checks, calibration, stopped reconciliation and independent cost verification are separate steps in [Recovery](RECOVERY.md).
